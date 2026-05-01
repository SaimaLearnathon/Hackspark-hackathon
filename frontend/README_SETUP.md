# Frontend Setup Instructions

## Installation

```bash
cd frontend
npm install
```

## Environment Configuration

Create a `.env` file in the frontend directory:

```
REACT_APP_API_BASE_URL=http://localhost:8000
```

Or for production, set it to your API gateway URL.

## Development

```bash
npm run dev
```

This will start the frontend on `http://localhost:3000`

## Build

```bash
npm run build
```

## Features

- **Login Page**: Users can log in with email and password
- **Register Page**: New users can create an account with name, email, and password
- **Dashboard**: Authenticated users see their profile information
- **Token Management**: JWT tokens are stored in localStorage
- **Error Handling**: User-friendly error messages for failed requests

## Backend Integration

The frontend communicates with the user-service at `POST /users/register` and `POST /users/login`.

Endpoints:

- `POST /users/register` - Register new user
- `POST /users/login` - User login
- `GET /users/me` - Get current user info (requires token)

Response format:

```json
{
  "token": "jwt_token_here",
  "user": {
    "id": 1,
    "name": "User Name",
    "email": "user@example.com"
  }
}
```

## API Base URL

The frontend will use the `REACT_APP_API_BASE_URL` environment variable.
For local development, it defaults to `http://localhost:8000`.
Update the `.env` file to point to your API server.
