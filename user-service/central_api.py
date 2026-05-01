import asyncio
import logging
import random

import httpx
from fastapi import HTTPException, status as http_status

from config import CENTRAL_API_TOKEN, CENTRAL_API_URL

logger = logging.getLogger("user-service.central_api")


async def get_central_user(user_id: int):
    if not CENTRAL_API_TOKEN:
        raise HTTPException(
            status_code=http_status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Central API token is not configured",
        )

    url = f"{CENTRAL_API_URL.rstrip('/')}/api/data/users/{user_id}"
    headers = {"Authorization": f"Bearer {CENTRAL_API_TOKEN}"}

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            for attempt in range(4):
                response = await client.get(url, headers=headers)
                if response.status_code == http_status.HTTP_429_TOO_MANY_REQUESTS and attempt < 3:
                    delay = retry_delay(response, attempt)
                    logger.warning(
                        "Central API rate limited path=/api/data/users/%s attempt=%s delay=%.2fs",
                        user_id,
                        attempt + 1,
                        delay,
                    )
                    await asyncio.sleep(delay)
                    continue
                break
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
            detail={
                "error": "Central API rate limit exceeded",
                "suggestion": "Please wait a minute and retry.",
            },
        )

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail="Central API request failed",
        )

    return response.json()


def retry_delay(response: httpx.Response, attempt: int):
    retry_after = response.headers.get("Retry-After")
    if retry_after:
        try:
            return max(1.0, float(retry_after))
        except ValueError:
            pass

    try:
        retry_after_seconds = response.json().get("retryAfterSeconds")
        if retry_after_seconds is not None:
            return max(1.0, float(retry_after_seconds))
    except Exception:
        pass

    return 2 * (2 ** attempt) * random.uniform(0.8, 1.2)
