# Frontend API Reference

Use the API Gateway as the frontend base URL:

```text
http://localhost:8000
```

In frontend code:

```js
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
```

## Health

### Get Platform Status

```http
GET /status
```

Example:

```js
const res = await fetch(`${API_BASE_URL}/status`);
const data = await res.json();
```

Response shape:

```json
{
  "service": "api-gateway",
  "status": "OK",
  "downstream": {
    "user-service": "OK",
    "rental-service": "OK",
    "analytics-service": "OK",
    "agentic-service": "OK"
  }
}
```

## Users

### Register

```http
POST /users/register
```

Body:

```json
{
  "name": "Test User",
  "email": "test@example.com",
  "password": "password123"
}
```

Response:

```json
{
  "token": "jwt-token",
  "user": {
    "id": 1,
    "name": "Test User",
    "email": "test@example.com"
  }
}
```

Possible errors:

```text
409 Duplicate email
```

### Login

```http
POST /users/login
```

Body:

```json
{
  "email": "test@example.com",
  "password": "password123"
}
```

Response:

```json
{
  "token": "jwt-token",
  "user": {
    "id": 1,
    "name": "Test User",
    "email": "test@example.com"
  }
}
```

Possible errors:

```text
401 Invalid credentials
```

### Current User

```http
GET /users/me
```

Headers:

```text
Authorization: Bearer <token>
```

Response:

```json
{
  "id": 1,
  "name": "Test User",
  "email": "test@example.com"
}
```

### User Discount

```http
GET /users/{userId}/discount
```

Example:

```http
GET /users/42/discount
```

Response:

```json
{
  "userId": 42,
  "securityScore": 85,
  "discountPercent": 20
}
```

Possible errors:

```text
404 User not found
```

## Products And Rentals

### Product List

```http
GET /rentals/products?page=1&limit=20
```

Optional query params:

```text
category
owner_id
page
limit
```

Examples:

```http
GET /rentals/products?page=1&limit=5
GET /rentals/products?category=TOOLS&page=1&limit=20
GET /rentals/products?owner_id=5021&page=1&limit=20
```

Response:

```json
{
  "data": [
    {
      "id": 1,
      "name": "Premium Kit #1",
      "category": "ELECTRONICS",
      "pricePerDay": 24.99,
      "ownerId": 5021
    }
  ],
  "page": 1,
  "limit": 20,
  "total": 500000,
  "totalPages": 25000
}
```

Invalid category response:

```json
{
  "detail": {
    "error": "Invalid category 'BAD'",
    "validCategories": ["ELECTRONICS", "TOOLS", "OUTDOOR"]
  }
}
```

### Product Detail

```http
GET /rentals/products/{productId}
```

Example:

```http
GET /rentals/products/42
```

Response:

```json
{
  "id": 42,
  "name": "Premium Kit #42",
  "category": "ELECTRONICS",
  "pricePerDay": 24.99,
  "ownerId": 5021
}
```

## Availability

### Product Availability

```http
GET /rentals/products/{productId}/availability?from=YYYY-MM-DD&to=YYYY-MM-DD
```

Example:

```http
GET /rentals/products/42/availability?from=2024-03-01&to=2024-03-14
```

Response:

```json
{
  "productId": 42,
  "from": "2024-03-01",
  "to": "2024-03-14",
  "available": false,
  "busyPeriods": [
    {
      "start": "2024-02-28",
      "end": "2024-03-05"
    }
  ],
  "freeWindows": [
    {
      "start": "2024-03-06",
      "end": "2024-03-14"
    }
  ]
}
```

Possible errors:

```text
400 Missing from/to
400 Invalid date format
400 from must not be after to
```

## Stats

### Kth Busiest Date

```http
GET /rentals/kth-busiest-date?from=YYYY-MM&to=YYYY-MM&k=number
```

Example:

```http
GET /rentals/kth-busiest-date?from=2024-01&to=2024-06&k=3
```

Response:

```json
{
  "from": "2024-01",
  "to": "2024-06",
  "k": 3,
  "date": "2024-03-15",
  "rentalCount": 412
}
```

Possible errors:

```text
400 Invalid YYYY-MM
400 k must be positive
400 from must not be after to
400 Max range is 12 months
404 k exceeds total number of distinct dates
```

### User Top Categories

```http
GET /rentals/users/{userId}/top-categories?k=number
```

Example:

```http
GET /rentals/users/101/top-categories?k=5
```

Response:

```json
{
  "userId": 101,
  "topCategories": [
    {
      "category": "ELECTRONICS",
      "rentalCount": 14
    },
    {
      "category": "OUTDOOR",
      "rentalCount": 9
    }
  ]
}
```

If the user has no rentals:

```json
{
  "userId": 101,
  "topCategories": []
}
```

Possible errors:

```text
400 k must be positive
```

## Free Streak

### Product Longest Free Streak

```http
GET /rentals/products/{productId}/free-streak?year=YYYY
```

Example:

```http
GET /rentals/products/77/free-streak?year=2023
```

Response:

```json
{
  "productId": 77,
  "year": 2023,
  "longestFreeStreak": {
    "from": "2023-04-10",
    "to": "2023-07-22",
    "days": 103
  }
}
```

If a product has no rentals in that year:

```json
{
  "productId": 77,
  "year": 2023,
  "longestFreeStreak": {
    "from": "2023-01-01",
    "to": "2023-12-31",
    "days": 365
  }
}
```

Possible errors:

```text
400 year must be positive
```

## Merged Feed

### Product Rental Feed

```http
GET /rentals/merged-feed?productIds=1,2,3&limit=30
```

Example:

```http
GET /rentals/merged-feed?productIds=12,47,88&limit=10
```

Response:

```json
{
  "productIds": [12, 47, 88],
  "limit": 10,
  "feed": [
    {
      "rentalId": 5041,
      "productId": 88,
      "rentalStart": "2024-01-01T00:00:00.000Z",
      "rentalEnd": "2024-01-05T00:00:00.000Z"
    }
  ]
}
```

Rules:

```text
productIds must contain 1-10 comma-separated integers
duplicate productIds are deduplicated
limit must be between 1 and 100
```

Possible errors:

```text
400 invalid productIds
400 invalid limit
```

## Analytics

### Peak 7-Day Window

```http
GET /analytics/peak-window?from=YYYY-MM&to=YYYY-MM
```

Example:

```http
GET /analytics/peak-window?from=2024-01&to=2024-06
```

Response:

```json
{
  "from": "2024-01",
  "to": "2024-06",
  "peakWindow": {
    "from": "2024-03-10",
    "to": "2024-03-16",
    "totalRentals": 2847
  }
}
```

Possible errors:

```text
400 Invalid YYYY-MM
400 from must not be after to
400 Max range is 12 months
400 Not enough data for a 7-day window
```

### Surge Days

```http
GET /analytics/surge-days?month=YYYY-MM
```

Example:

```http
GET /analytics/surge-days?month=2024-03
```

Response:

```json
{
  "month": "2024-03",
  "data": [
    {
      "date": "2024-03-01",
      "count": 342,
      "nextSurgeDate": "2024-03-04",
      "daysUntil": 3
    },
    {
      "date": "2024-03-31",
      "count": 380,
      "nextSurgeDate": null,
      "daysUntil": null
    }
  ]
}
```

Possible errors:

```text
400 Invalid YYYY-MM
```

### Seasonal Recommendations

```http
GET /analytics/recommendations?date=YYYY-MM-DD&limit=number
```

Example:

```http
GET /analytics/recommendations?date=2024-06-15&limit=10
```

Response:

```json
{
  "date": "2024-06-15",
  "recommendations": [
    {
      "productId": 1042,
      "name": "Elite Tent #1042",
      "category": "OUTDOOR",
      "score": 24
    }
  ]
}
```

Possible errors:

```text
400 Invalid YYYY-MM-DD
400 limit must be a positive integer, max 50
```

## Chat

```http
POST /chat
```

Body:

```json
{
  "sessionId": "abc123",
  "message": "Which products are trending for 2024-06-15?"
}
```

Response:

```json
{
  "sessionId": "abc123",
  "reply": "Grounded assistant reply..."
}
```

Off-topic messages return a polite refusal without calling the LLM or data services.

### Chat Sessions

```http
GET /chat/sessions
```

Response:

```json
{
  "sessions": [
    {
      "sessionId": "abc123",
      "name": "Trending Products",
      "lastMessageAt": "2026-05-01T10:05:00Z"
    }
  ]
}
```

### Chat History

```http
GET /chat/{sessionId}/history
```

Response:

```json
{
  "sessionId": "abc123",
  "name": "Trending Products",
  "messages": [
    {
      "role": "user",
      "content": "Which products are trending?",
      "timestamp": "2026-05-01T10:01:00Z"
    },
    {
      "role": "assistant",
      "content": "Grounded assistant reply...",
      "timestamp": "2026-05-01T10:01:02Z"
    }
  ]
}
```

### Delete Chat Session

```http
DELETE /chat/{sessionId}
```

Response:

```json
{
  "sessionId": "abc123",
  "deleted": true
}
```

## Gateway Proxy Notes

The gateway currently forwards:

```text
/users/*     -> user-service
/rentals/*   -> rental-service
/analytics/* -> analytics-service
/chat/*      -> agentic-service
```

The user, rental, analytics, and chat routes listed above are implemented.
