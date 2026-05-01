# RentPi — Microservice Platform

> **HACKSPARK · Technocracy Lite · Dept. of ECE, RUET**  
> A full-stack rental marketplace platform built microservice by microservice in 10 hours.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Architecture](#2-architecture)
3. [Tech Stack](#3-tech-stack)
4. [Quick Start](#4-quick-start)
5. [Environment Variables](#5-environment-variables)
6. [Services](#6-services)
   - [API Gateway](#61-api-gateway-port-8000)
   - [User Service](#62-user-service-port-8001)
   - [Rental Service](#63-rental-service-port-8002)
   - [Analytics Service](#64-analytics-service-port-8003)
   - [Agentic Service](#65-agentic-service-port-8004)
   - [Frontend](#66-frontend-port-3000)
7. [API Reference](#7-api-reference)
   - [Health & Status](#71-health--status)
   - [User Endpoints](#72-user-endpoints)
   - [Rental Endpoints](#73-rental-endpoints)
   - [Analytics Endpoints](#74-analytics-endpoints)
   - [Chat Endpoints](#75-chat-endpoints)
8. [Frontend Pages](#8-frontend-pages)
9. [Data Models](#9-data-models)
10. [Algorithms & Design Decisions](#10-algorithms--design-decisions)
11. [Docker & Infrastructure](#11-docker--infrastructure)

---

## 1. Project Overview

**RentPi** is a rental marketplace where people rent anything — electronics, vehicles, tools, outdoor gear, musical instruments, and more. This project rebuilds the platform from scratch as a set of independently deployable microservices, backed by real historical data from a Central API.

The platform implements:

- User registration and JWT-based authentication
- Product browsing with category filtering and pagination
- Rental availability checking with interval merging
- Advanced analytics (peak windows, surge detection, seasonal recommendations)
- An AI-powered chatbot assistant grounded in live rental data
- Persistent, named chat sessions backed by MongoDB
- A full React frontend with 7 pages

---

## 2. Architecture

```
  Browser
     │
     ▼
  frontend          :3000   (React + Vite)
     │
     ▼
  api-gateway       :8000   (single entry point, reverse proxy)
   │    │    │    │
   ▼    ▼    ▼    ▼
 user rental ana agentic
 :8001 :8002 :8003 :8004
   │           │  │
   ▼           ▼  ▼
postgres     mongo   (internal HTTP calls between services)
 :5432       :27017
               │
               ▼ (Bearer token)
    Central API (external, read-only)
    https://technocracy.brittoo.xyz
    Rate limit: 30 req/min/token
```

### Service Responsibilities

| Service | Port | Storage | Responsibility |
|---|---|---|---|
| `api-gateway` | 8000 | — | Route all requests, aggregate health checks |
| `user-service` | 8001 | PostgreSQL | Auth (register/login/JWT), discount tiers |
| `rental-service` | 8002 | Central API | Products, availability, stats, feed |
| `analytics-service` | 8003 | Central API | Peak windows, surge detection, recommendations |
| `agentic-service` | 8004 | MongoDB + Central API | AI chatbot with session memory |
| `frontend` | 3000 | — | React UI, talks to gateway only |

### Inter-Service Communication

All services communicate over Docker's internal bridge network using service names as hostnames:

```
http://user-service:8001
http://rental-service:8002
http://analytics-service:8003
http://agentic-service:8004
```

The frontend and external clients communicate exclusively through the API Gateway at port 8000. No service or client ever calls the Central API directly — all external data flows through the backend services.

---

## 3. Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | Python 3.12 · FastAPI · Uvicorn |
| Frontend | React 18 · Vite · React Router v6 · Axios |
| Relational DB | PostgreSQL 16 (via psycopg2) |
| Document DB | MongoDB 7 (via PyMongo) |
| Auth | JWT (python-jose) · bcrypt password hashing |
| HTTP client | httpx (async) |
| LLM | Google Gemini 2.5 Flash (via REST API) |
| Containerisation | Docker · Docker Compose |
| Networking | Docker bridge network (`rentpi-net`) |

---

## 4. Quick Start

### Prerequisites

- **Docker Desktop** v24+ (set RAM ≥ 6 GB on Windows)
- **Git**

### Setup

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd <repo-root>

# 2. Create your env file
cp .env.example .env
# Edit .env and set CENTRAL_API_TOKEN to the token provided by judges

# 3. Build and start everything
docker-compose up --build
```

All services start in dependency order. The first build takes 3–5 minutes. Once healthy, the platform is available at:

| URL | Service |
|---|---|
| http://localhost:3000 | Frontend UI |
| http://localhost:8000 | API Gateway |
| http://localhost:8001 | User Service (direct) |
| http://localhost:8002 | Rental Service (direct) |
| http://localhost:8003 | Analytics Service (direct) |
| http://localhost:8004 | Agentic Service (direct) |

### Verify the stack is healthy

```bash
curl http://localhost:8000/status
```

Expected response:

```json
{
  "service": "api-gateway",
  "status": "OK",
  "downstream": {
    "user-service":      "OK",
    "rental-service":    "OK",
    "analytics-service": "OK",
    "agentic-service":   "OK"
  }
}
```

---

## 5. Environment Variables

Copy `.env.example` to `.env` and fill in the required values. Never commit the `.env` file.

| Variable | Required | Description |
|---|---|---|
| `CENTRAL_API_TOKEN` | ✅ | Bearer token for the judge's Central API |
| `CENTRAL_API_URL` | ✅ | Central API base URL (`https://technocracy.brittoo.xyz`) |
| `JWT_SECRET` | ✅ | Secret key used to sign JWTs (long random string) |
| `DATABASE_URL` | ✅ | PostgreSQL DSN (`postgresql://user:pass@postgres:5432/db`) |
| `MONGO_URI` | ✅ | MongoDB URI (`mongodb://mongodb:27017`) |
| `GEMINI_API_KEY` | ✅ | Google Gemini API key for the chatbot LLM |
| `POSTGRES_USER` | optional | Defaults to `rentpi` |
| `POSTGRES_PASSWORD` | optional | Defaults to `localpassword` |
| `POSTGRES_DB` | optional | Defaults to `rentpi_local` |
| `GATEWAY_PORT` | optional | Defaults to `8000` |
| `USER_SERVICE_PORT` | optional | Defaults to `8001` |
| `RENTAL_SERVICE_PORT` | optional | Defaults to `8002` |
| `ANALYTICS_SERVICE_PORT` | optional | Defaults to `8003` |
| `AGENTIC_SERVICE_PORT` | optional | Defaults to `8004` |
| `FRONTEND_PORT` | optional | Defaults to `3000` |

---

## 6. Services

### 6.1 API Gateway (port 8000)

The single entry point for all external traffic. It is a thin reverse proxy that:

- Aggregates health checks from all four downstream services **in parallel** (`asyncio.gather`). If a service is unreachable it reports `"UNREACHABLE"` instead of crashing.
- Routes requests by URL prefix to the correct downstream service:
  - `/users/*` → user-service
  - `/rentals/*` → rental-service
  - `/analytics/*` → analytics-service
  - `/chat/*` → agentic-service
- Strips and re-adds headers as needed (removes `host`, `content-length`).
- Forwards all query parameters unchanged.
- Uses a 180-second timeout for proxied requests to accommodate long-running analytics calls.

**Key file:** `api-gateway/main.py`

---

### 6.2 User Service (port 8001)

Handles all user identity and authentication concerns, backed by PostgreSQL.

**Authentication flow:**
1. `POST /users/register` — accepts `{ name, email, password }`, hashes the password with bcrypt, stores the user, and returns a JWT.
2. `POST /users/login` — validates credentials, returns a JWT on success or `401` on failure. Duplicate email registration returns `409 Conflict`.
3. `GET /users/me` — protected endpoint; decodes the `Authorization: Bearer <token>` header and returns the user's profile.

**Discount tier logic:**

The service fetches a user's `securityScore` from the Central API and maps it to a discount percentage:

| Security Score | Discount |
|---|---|
| 80 – 100 | 20% |
| 60 – 79 | 15% |
| 40 – 59 | 10% |
| 20 – 39 | 5% |
| 0 – 19 | 0% |

**Key files:** `user-service/routers/users.py`, `user-service/security.py`, `user-service/database.py`

---

### 6.3 Rental Service (port 8002)

Serves as the data layer for all product and rental queries. All data is sourced from the Central API. Implements several non-trivial algorithms.

**Product proxy:** Transparently forwards product list and detail requests to the Central API, automatically attaching the bearer token. Invalid category names are validated against a cached category list before the upstream call is made — the cache prevents repeated calls to `/api/data/categories`.

**Availability checking (interval merging):**
The service fetches all rental records for a product, sorts them by start date, and merges overlapping intervals in a single linear pass. It then computes free windows within the requested date range. This correctly handles cases where multiple rentals overlap each other.

**K-th busiest date:**
Fetches per-day rental counts for a date range (up to 12 months), then uses a min-heap of size K to find the K-th largest count in O(n log K) time rather than sorting the entire dataset.

**Top user categories:**
Fetches all rentals for a user, collects the unique product IDs, fetches product details in batches of up to 50 using the `/api/data/products/batch` endpoint, tallies category counts, and returns the top K using a min-heap.

**Merged chronological feed:**
Fetches rental histories for up to 10 products (each already sorted by `rentalStart`), then merges K sorted lists by repeatedly merging pairs in O(N · K · log K) total work, returning only the first `limit` records.

**Longest free streak:**
Fetches all rentals for a product within a year, clips them to the year boundary, merges overlapping intervals, and scans the gaps to find the longest continuous un-rented period.

**Key files:** `rental-service/routers/products.py`, `rental-service/services/`

---

### 6.4 Analytics Service (port 8003)

Provides platform-wide trend analysis. All computation is done over data fetched from the Central API, with in-process caching of daily count data to avoid redundant API calls.

**Peak window (sliding window, O(n)):**
Fetches per-day rental counts for the requested month range. Fills in missing dates with zero. Applies a fixed-size sliding window of 7 days, maintaining a running sum as the window advances — no inner-loop re-summation.

**Surge day detection (monotonic stack, O(n)):**
For each day in a month, finds the next day with a strictly higher rental count. Uses a monotonic decreasing stack so each day is processed once, producing an O(n) solution rather than the naïve O(n²) nested loop.

**Seasonal recommendations:**
Identifies the top products rented during a 15-day window (±7 days around the target date) across the past two years. Uses `heapq.nlargest` for O(n log k) selection. Handles year-boundary windows (e.g. Dec 27 – Jan 10) correctly via the `dateutil` library. Results are cached per (date, limit) pair.

**Key files:** `analytics-service/main.py`, `analytics-service/dates.py`, `analytics-service/central_api.py`

---

### 6.5 Agentic Service (port 8004)

An AI-powered chat assistant grounded in live RentPi data, with conversation memory stored in MongoDB.

**Topic guard:**
A keyword pre-check runs before any LLM or API call. If the message does not contain any recognised RentPi keyword (rental, product, category, availability, discount, surge, peak, trending, etc.), a canned refusal is returned immediately at zero API cost.

**Data grounding:**
For on-topic messages the service inspects the message content and calls the most relevant internal endpoint to fetch real data before constructing the LLM prompt:

| User asks about | Data fetched from |
|---|---|
| Availability | `rental-service` `/rentals/products/:id/availability` |
| Discount | `user-service` `/users/:id/discount` |
| Surge days | `analytics-service` `/analytics/surge-days` |
| Peak window | `analytics-service` `/analytics/peak-window` |
| Recommendations / trending | `analytics-service` `/analytics/recommendations` |
| Most rented category | Central API `/api/data/rentals/stats?group_by=category` |
| Busiest date | `rental-service` `/rentals/kth-busiest-date` |

The fetched data is injected into the LLM system prompt so the assistant never hallucinated numbers.

**Session memory:**
Chat history is stored in MongoDB. When a session ID is reused, all prior messages are loaded and passed to the LLM as conversation history, making sessions fully resumable. On the first message of a new session, a second lightweight LLM call auto-generates a short 3–5 word session name.

**MongoDB collections:**

`sessions` — stores `sessionId`, `name`, `createdAt`, `lastMessageAt`

`messages` — stores `sessionId`, `role` (`user` | `assistant`), `content`, `timestamp`

**Key files:** `agentic-service/main.py`, `agentic-service/grounding.py`, `agentic-service/llm.py`, `agentic-service/database.py`

---

### 6.6 Frontend (port 3000)

A React 18 single-page application built with Vite. All API calls go through the API Gateway — no service or Central API is contacted directly from the browser.

**Routing** is handled by React Router v6. Protected routes redirect unauthenticated users to `/login`. JWT tokens and user profiles are persisted in `localStorage`.

**Pages:**

| Route | Component | Description |
|---|---|---|
| `/login` | `Login.jsx` | Login form |
| `/register` | `Register.jsx` | Registration form |
| `/dashboard` | `Dashboard.jsx` | Overview / home |
| `/products` | `Products.jsx` | Paginated product list with category filter |
| `/availability` | `Availability.jsx` | Product availability checker |
| `/chat` | `Chat.jsx` | Full AI chatbot with session sidebar |
| `/profile` | `UserProfile.jsx` | User profile and discount tier |
| `/categories` | `CategoryExplorer.jsx` | Category rental trend explorer |
| `/trending` | `Trending.jsx` | Today's seasonal product recommendations |

---

## 7. API Reference

All endpoints below are accessible through the API Gateway at `http://localhost:8000`. Replace `8000` with the direct service port to call services individually.

### 7.1 Health & Status

#### `GET /status`

Aggregated health check across all services.

```json
{
  "service": "api-gateway",
  "status": "OK",
  "downstream": {
    "user-service":      "OK",
    "rental-service":    "OK",
    "analytics-service": "OK",
    "agentic-service":   "OK"
  }
}
```

Each downstream service also exposes `GET /status` independently:

```json
{ "service": "user-service", "status": "OK" }
```

---

### 7.2 User Endpoints

#### `POST /users/register`

Register a new user. Returns a JWT token.

**Request body:**
```json
{ "name": "Alice", "email": "alice@example.com", "password": "secret123" }
```

**Response `201`:**
```json
{
  "token": "<jwt>",
  "user": { "id": 1, "name": "Alice", "email": "alice@example.com" }
}
```

**Errors:** `409` if email is already registered.

---

#### `POST /users/login`

Authenticate an existing user.

**Request body:**
```json
{ "email": "alice@example.com", "password": "secret123" }
```

**Response `200`:**
```json
{
  "token": "<jwt>",
  "user": { "id": 1, "name": "Alice", "email": "alice@example.com" }
}
```

**Errors:** `401` on invalid credentials.

---

#### `GET /users/me`

Returns the authenticated user's profile. Requires `Authorization: Bearer <token>` header.

```json
{ "id": 1, "name": "Alice", "email": "alice@example.com" }
```

---

#### `GET /users/:id/discount`

Returns a user's security score and computed discount tier from the Central API.

```json
{ "userId": 42, "securityScore": 85, "discountPercent": 20 }
```

**Errors:** `404` if the user does not exist in the Central API.

---

### 7.3 Rental Endpoints

#### `GET /rentals/products`

List products with optional filtering. Validates category against the Central API's category list (cached).

**Query params:** `category`, `page`, `limit`, `owner_id`

```json
{
  "data": [{ "id": 1, "name": "Premium Kit #1", "category": "ELECTRONICS", "pricePerDay": 24.99, "ownerId": 5021 }],
  "page": 1, "limit": 50, "total": 500000, "totalPages": 10000
}
```

**Errors:** `400` with a list of valid categories if `category` is not recognised.

---

#### `GET /rentals/products/:id`

Get a single product by ID.

---

#### `GET /rentals/products/:id/availability`

Check whether a product is available for a given date range.

**Query params:** `from` (YYYY-MM-DD), `to` (YYYY-MM-DD)

```json
{
  "productId": 42,
  "from": "2024-03-01",
  "to":   "2024-03-14",
  "available": false,
  "busyPeriods": [
    { "start": "2024-02-28", "end": "2024-03-05" },
    { "start": "2024-03-09", "end": "2024-03-16" }
  ],
  "freeWindows": [
    { "start": "2024-03-06", "end": "2024-03-08" }
  ]
}
```

---

#### `GET /rentals/products/:id/free-streak`

Find the longest continuous un-rented period for a product within a given year.

**Query params:** `year` (integer)

```json
{
  "productId": 77,
  "year": 2023,
  "longestFreeStreak": {
    "from": "2023-04-10",
    "to":   "2023-07-22",
    "days": 103
  }
}
```

---

#### `GET /rentals/kth-busiest-date`

Find the K-th busiest day within a date range (by rental count).

**Query params:** `from` (YYYY-MM), `to` (YYYY-MM), `k` (positive integer)

**Constraints:** `from` ≤ `to`, max 12-month range.

```json
{ "from": "2024-01", "to": "2024-06", "k": 3, "date": "2024-03-15", "rentalCount": 412 }
```

**Errors:** `400` on invalid params, `404` if K exceeds available distinct dates.

---

#### `GET /rentals/users/:id/top-categories`

Return the top K categories a user has rented most often.

**Query params:** `k` (positive integer, default 5)

```json
{
  "userId": 101,
  "topCategories": [
    { "category": "ELECTRONICS", "rentalCount": 14 },
    { "category": "OUTDOOR",     "rentalCount": 9  }
  ]
}
```

---

#### `GET /rentals/merged-feed`

Merge the rental histories of multiple products into a single chronological feed.

**Query params:** `productIds` (1–10 comma-separated integers), `limit` (1–100, default 30)

```json
{
  "productIds": [12, 47, 88],
  "limit": 30,
  "feed": [
    { "rentalId": 5041, "productId": 88, "rentalStart": "2024-01-01", "rentalEnd": "2024-01-05" }
  ]
}
```

---

### 7.4 Analytics Endpoints

#### `GET /analytics/peak-window`

Find the 7-day window with the highest combined rental count in the given range.

**Query params:** `from` (YYYY-MM), `to` (YYYY-MM)

**Constraints:** `from` ≤ `to`, max 12-month range, range must span ≥ 7 days.

```json
{
  "from": "2024-01", "to": "2024-06",
  "peakWindow": {
    "from": "2024-03-10", "to": "2024-03-16", "totalRentals": 2847
  }
}
```

---

#### `GET /analytics/surge-days`

For each day in a month, find the next day with a strictly higher rental count.

**Query params:** `month` (YYYY-MM)

```json
{
  "month": "2024-03",
  "data": [
    { "date": "2024-03-01", "count": 342, "nextSurgeDate": "2024-03-04", "daysUntil": 3 },
    { "date": "2024-03-31", "count": 380, "nextSurgeDate": null, "daysUntil": null }
  ]
}
```

---

#### `GET /analytics/recommendations`

Find the top products rented during the same seasonal window (±7 days) across the past 2 years.

**Query params:** `date` (YYYY-MM-DD), `limit` (1–50, default 10)

```json
{
  "date": "2024-06-15",
  "recommendations": [
    { "productId": 1042, "name": "Elite Tent #1042", "category": "OUTDOOR", "score": 24 }
  ]
}
```

---

### 7.5 Chat Endpoints

#### `POST /chat`

Send a message to the AI assistant. Creates a new session if `sessionId` is new.

**Request body:**
```json
{ "sessionId": "abc123", "message": "Which category had the most rentals?" }
```

**Response:**
```json
{ "sessionId": "abc123", "reply": "ELECTRONICS led with 38,420 rentals." }
```

Off-topic messages are refused without an LLM call:
```json
{ "sessionId": "abc123", "reply": "I can only help with RentPi rentals, products, categories, availability, trends, and discounts." }
```

---

#### `GET /chat/sessions`

List all chat sessions sorted by most-recently-active first.

```json
{
  "sessions": [
    { "sessionId": "abc123", "name": "Peak Electronics Rental Period", "lastMessageAt": "2024-06-15T10:05:00Z" }
  ]
}
```

---

#### `GET /chat/:sessionId/history`

Get the full message history for a session.

```json
{
  "sessionId": "abc123",
  "name": "Peak Electronics Rental Period",
  "messages": [
    { "role": "user",      "content": "When did electronics peak?",           "timestamp": "2024-06-15T10:01:00Z" },
    { "role": "assistant", "content": "Electronics peaked on March 15, 2024.", "timestamp": "2024-06-15T10:01:02Z" }
  ]
}
```

**Errors:** `404` if session not found.

---

#### `DELETE /chat/:sessionId`

Delete a session and all of its messages.

```json
{ "sessionId": "abc123", "deleted": true }
```

---

## 8. Frontend Pages

### `/login` and `/register`

Standard auth forms. On success the JWT and user profile are saved to `localStorage` and the user is redirected to `/dashboard`.

### `/dashboard`

Landing page after login. Provides navigation to all other sections.

### `/products`

Paginated product catalogue. Supports filtering by category via a dropdown populated from the API. Clicking a product shows its details.

### `/availability`

Enter a product ID and a date range. Displays busy periods and free windows returned by the availability endpoint, with a clear visual indicator of whether the product is available.

### `/chat`

Full chatbot interface:
- **Session sidebar** lists all past sessions (name + last active time), sorted most-recent first. Clicking a session loads its full history.
- **New Chat** button generates a fresh UUID session ID.
- Messages appear in chat bubbles (user right, assistant left).
- A typing indicator is shown while waiting for a reply. The input is disabled until the reply arrives.
- Send on Enter or button click.

### `/profile`

Shows the logged-in user's name, email, and their current discount tier fetched from the API.

### `/categories`

Category explorer — shows rental trends and stats per category sourced from analytics endpoints.

### `/trending`

Displays today's seasonal product recommendations as cards showing product name, category badge, and score. Cards are shown as skeletons while loading. Includes a refresh button.

---

## 9. Data Models

### PostgreSQL — `users` table

| Column | Type | Notes |
|---|---|---|
| `id` | SERIAL | Primary key |
| `name` | VARCHAR | Display name |
| `email` | VARCHAR | Unique, lowercased |
| `password_hash` | VARCHAR | bcrypt hash |

### MongoDB — `sessions` collection

| Field | Type | Notes |
|---|---|---|
| `sessionId` | String | Unique, indexed |
| `name` | String | Auto-generated by LLM on first message |
| `createdAt` | ISODate | |
| `lastMessageAt` | ISODate | Updated on every new message |

### MongoDB — `messages` collection

| Field | Type | Notes |
|---|---|---|
| `sessionId` | String | Indexed |
| `role` | String | `"user"` or `"assistant"` |
| `content` | String | Message text |
| `timestamp` | ISODate | |

### Central API — Product

```json
{ "id": 1, "name": "Premium Kit #1", "category": "ELECTRONICS", "pricePerDay": 24.99, "ownerId": 5021 }
```

### Central API — Rental

```json
{
  "id": 1, "productId": 420, "ownerId": 5021, "renterId": 8834,
  "rentalStart": "2023-06-01T00:00:00.000Z",
  "rentalEnd":   "2023-06-08T00:00:00.000Z",
  "discountPercent": 15
}
```

---

## 10. Algorithms & Design Decisions

### Interval Merging (P7, P10)

Used in availability checking and free-streak calculation. Sort all rental intervals by start date, then scan once: extend the current merged interval if the next one overlaps, otherwise close it and start a new one. This runs in O(n log n) (dominated by the sort) and correctly handles all overlap patterns.

### K-th Largest with Min-Heap (P8, P9)

Instead of sorting all N items and indexing by K, a min-heap of size K is maintained. Each new item replaces the heap minimum if it is larger. Final complexity is O(n log K) instead of O(n log n). This is the standard "top-K" pattern.

### Sliding Window (P11)

The 7-day peak window problem has an O(n) solution: compute the initial window sum, then slide one day at a time — add the incoming day's count and subtract the outgoing day's count. No inner loop summation.

### Monotonic Stack (P13)

For surge-day detection, a stack of "waiting" indices is maintained. When a new day's count exceeds the count of the day at the top of the stack, that top is resolved (its next surge day is the current day). Each index is pushed and popped at most once, giving O(n).

### K sorted lists merge (P12)

Each product's rental list is already sorted. Rather than concatenating all lists and re-sorting (O(N log N)), pairs of sorted lists are merged recursively using a two-pointer merge (O(N)). Merging K lists this way takes O(N · log K) total.

### Category caching

Valid categories from the Central API are fetched once on first request and stored in memory for the lifetime of the container. This avoids repeated API calls on every product listing request, conserving the 30 req/min rate limit.

---

## 11. Docker & Infrastructure

### Multistage Dockerfiles

Each service uses a two-stage build: a `builder` stage that installs all dependencies (including dev tools), and a lean `runtime` stage that copies only the installed packages and source code. This keeps final images small.

Target image sizes:

| Service | Target |
|---|---|
| api-gateway | < 150 MB |
| user-service | < 150 MB |
| rental-service | < 150 MB |
| analytics-service | < 150 MB |
| agentic-service | < 300 MB |
| frontend | < 50 MB |

### Health checks

Every service declares a `healthcheck` in `docker-compose.yml` pointing to its `/status` endpoint:

```yaml
healthcheck:
  test: ["CMD-SHELL", "wget -qO- http://localhost:<PORT>/status || exit 1"]
  interval: 15s
  timeout: 5s
  retries: 3
```

### Startup ordering

`depends_on` with `condition: service_healthy` ensures services start in a safe order:

```
postgres → user-service
user-service → rental-service → agentic-service
analytics-service → agentic-service
mongodb → agentic-service
{all services} → api-gateway → frontend
```

### Named volumes

PostgreSQL and MongoDB data is persisted in named Docker volumes (`postgres_data`, `mongo_data`) so data survives container restarts.

### Network

All services communicate over a single Docker bridge network named `rentpi-net`. Internal DNS resolution (e.g. `http://user-service:8001`) is provided automatically by Docker Compose.

---

*Built at HACKSPARK · Technocracy Lite · Dept. of ECE, RUET*
