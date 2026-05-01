import asyncio
import logging
import random

import httpx
from fastapi import HTTPException

from config import CENTRAL_API_TOKEN, CENTRAL_API_URL

logger = logging.getLogger("rental-service.central_api")


async def fetch_from_central_api(path: str, params: dict | None = None):
    if not CENTRAL_API_TOKEN:
        raise HTTPException(status_code=500, detail="Central API token is not configured")

    headers = {"Authorization": f"Bearer {CENTRAL_API_TOKEN}"}
    url = f"{CENTRAL_API_URL.rstrip('/')}{path}"

    async with httpx.AsyncClient(timeout=20.0) as client:
        for attempt in range(4):
            try:
                response = await client.get(url, headers=headers, params=params)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as exc:
                status_code = exc.response.status_code
                detail = central_error_detail(exc.response)

                if status_code == 429 and attempt < 3:
                    delay = retry_delay(exc.response, attempt)
                    logger.warning(
                        "Central API rate limited path=%s attempt=%s delay=%.2fs",
                        path,
                        attempt + 1,
                        delay,
                    )
                    await asyncio.sleep(delay)
                    continue
                if status_code == 404:
                    raise HTTPException(status_code=404, detail="Resource not found in Central API")
                if status_code == 429:
                    raise HTTPException(
                        status_code=503,
                        detail={
                            "error": "Central API rate limit exceeded",
                            "suggestion": "Please wait a minute and retry.",
                        },
                    )
                if status_code >= 500:
                    raise HTTPException(status_code=502, detail=f"Central API is unavailable: {detail}")

                raise HTTPException(status_code=status_code, detail=detail)
            except httpx.RequestError as exc:
                raise HTTPException(
                    status_code=502,
                    detail=f"Failed to connect to Central API: {type(exc).__name__}",
                )


def central_error_detail(response: httpx.Response):
    try:
        error_data = response.json()
        return error_data.get("error") or error_data.get("message") or "Central API error"
    except Exception:
        return response.text or "Central API error"


def retry_delay(response: httpx.Response, attempt: int):
    retry_after = response.headers.get("Retry-After")
    if retry_after:
        try:
            return max(1.0, float(retry_after))
        except ValueError:
            pass

    try:
        data = response.json()
        retry_after_seconds = data.get("retryAfterSeconds")
        if retry_after_seconds is not None:
            return max(1.0, float(retry_after_seconds))
    except Exception:
        pass

    return 2 * (2 ** attempt) * random.uniform(0.8, 1.2)
