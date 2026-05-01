import asyncio

from fastapi import HTTPException

from central_api import fetch_from_central_api

_categories_cache = None
_categories_lock = asyncio.Lock()


async def get_valid_categories():
    global _categories_cache

    if _categories_cache is not None:
        return _categories_cache

    async with _categories_lock:
        if _categories_cache is not None:
            return _categories_cache

        response = await fetch_from_central_api("/api/data/categories")
        categories = response.get("categories")

        if not isinstance(categories, list):
            raise HTTPException(status_code=502, detail="Central API returned invalid categories data")

        _categories_cache = categories
        return _categories_cache
