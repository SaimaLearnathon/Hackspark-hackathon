import os
import asyncio
import httpx
from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

CENTRAL_API_URL = os.getenv("CENTRAL_API_URL", "https://technocracy.brittoo.xyz")
CATEGORIES_CACHE = None
CATEGORIES_LOCK = asyncio.Lock()

@app.get("/status")
def status_endpoint():
    return {"service": os.getenv("SERVICE_NAME", "rental-service"), "status": "OK"}

async def fetch_from_central_api(path: str, params: dict = None):
    token = os.getenv("CENTRAL_API_TOKEN")
    if not token:
        raise HTTPException(status_code=500, detail="Central API token is not configured")
        
    headers = {"Authorization": f"Bearer {token}"}
    url = f"{CENTRAL_API_URL}{path}"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code
            detail = "Central API error"
            try:
                error_data = e.response.json()
                if "error" in error_data:
                    detail = error_data["error"]
                elif "message" in error_data:
                    detail = error_data["message"]
            except Exception:
                detail = e.response.text or "Central API error"
            
            if status_code == 404:
                raise HTTPException(status_code=404, detail="Resource not found in Central API")
            elif status_code == 429:
                raise HTTPException(status_code=429, detail=f"Rate limit exceeded: {detail}")
            elif status_code >= 500:
                raise HTTPException(status_code=502, detail=f"Central API is unavailable: {detail}")
            else:
                raise HTTPException(status_code=status_code, detail=detail)
        except httpx.RequestError as e:
            print(f"RequestError for URL: {url}, Error: {repr(e)}")
            raise HTTPException(status_code=502, detail=f"Failed to connect to Central API: {type(e).__name__} - {repr(e)}")

async def get_valid_categories():
    global CATEGORIES_CACHE

    if CATEGORIES_CACHE is not None:
        return CATEGORIES_CACHE

    async with CATEGORIES_LOCK:
        if CATEGORIES_CACHE is not None:
            return CATEGORIES_CACHE

        response = await fetch_from_central_api("/api/data/categories")
        categories = response.get("categories")

        if not isinstance(categories, list):
            raise HTTPException(status_code=502, detail="Central API returned invalid categories data")

        CATEGORIES_CACHE = categories
        return CATEGORIES_CACHE

@app.get("/rentals/products")
async def get_products(request: Request):
    params = dict(request.query_params)
    category = params.get("category")

    if category:
        valid_categories = await get_valid_categories()
        if category not in valid_categories:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": f"Invalid category '{category}'",
                    "validCategories": valid_categories,
                },
            )

    return await fetch_from_central_api("/api/data/products", params)

@app.get("/rentals/products/{product_id}")
async def get_product(product_id: str, request: Request):
    params = dict(request.query_params)
    return await fetch_from_central_api(f"/api/data/products/{product_id}", params)
