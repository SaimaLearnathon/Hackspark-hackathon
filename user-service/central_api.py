import httpx
from fastapi import HTTPException, status as http_status

from config import CENTRAL_API_TOKEN, CENTRAL_API_URL


async def get_central_user(user_id: int):
    if not CENTRAL_API_TOKEN:
        raise HTTPException(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Central API token is not configured",
        )

    url = f"{CENTRAL_API_URL.rstrip('/')}/api/data/users/{user_id}"
    headers = {"Authorization": f"Bearer {CENTRAL_API_TOKEN}"}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=headers)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Central API is unavailable",
        )

    if response.status_code == http_status.HTTP_404_NOT_FOUND:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if response.status_code == http_status.HTTP_429_TOO_MANY_REQUESTS:
        raise HTTPException(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Central API rate limit exceeded",
        )

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail="Central API request failed",
        )

    return response.json()
