import httpx
from fastapi import HTTPException

from config import CENTRAL_API_TOKEN, CENTRAL_API_URL


async def fetch_from_central_api(path: str, params: dict | None = None):
    if not CENTRAL_API_TOKEN:
        raise HTTPException(status_code=500, detail="Central API token is not configured")

    headers = {"Authorization": f"Bearer {CENTRAL_API_TOKEN}"}
    url = f"{CENTRAL_API_URL.rstrip('/')}{path}"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            detail = central_error_detail(exc.response)

            if status_code == 404:
                raise HTTPException(status_code=404, detail="Resource not found in Central API")
            if status_code == 429:
                raise HTTPException(status_code=429, detail=f"Rate limit exceeded: {detail}")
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
