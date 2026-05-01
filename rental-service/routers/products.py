from fastapi import APIRouter, HTTPException, Query, Request

from central_api import fetch_from_central_api
from services.availability import product_availability, product_free_streak
from services.categories import get_valid_categories
from services.feed import merged_feed, parse_product_ids
from services.preferences import top_user_categories
from services.stats import kth_busiest_date
from utils.dates import parse_date

router = APIRouter(prefix="/rentals")


@router.get("/products")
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


@router.get("/products/{product_id}")
async def get_product(product_id: str, request: Request):
    params = dict(request.query_params)
    return await fetch_from_central_api(f"/api/data/products/{product_id}", params)


@router.get("/kth-busiest-date")
async def get_kth_busiest_date(
    from_: str = Query(alias="from"),
    to: str = Query(),
    k: int = Query(),
):
    return await kth_busiest_date(from_, to, k)


@router.get("/users/{user_id}/top-categories")
async def get_top_categories(user_id: int, k: int = Query(default=5)):
    return await top_user_categories(user_id, k)


@router.get("/merged-feed")
async def get_merged_feed(
    productIds: str = Query(),
    limit: int = Query(default=30),
):
    product_ids = parse_product_ids(productIds)
    return await merged_feed(product_ids, limit)


@router.get("/products/{product_id}/availability")
async def get_product_availability(
    product_id: int,
    from_: str = Query(default=None, alias="from"),
    to: str = None,
):
    if from_ is None:
        raise HTTPException(status_code=400, detail="from query parameter is required")
    if to is None:
        raise HTTPException(status_code=400, detail="to query parameter is required")

    requested_from = parse_date(from_, "from")
    requested_to = parse_date(to, "to")

    if requested_from > requested_to:
        raise HTTPException(status_code=400, detail="from must not be after to")

    availability = await product_availability(product_id, requested_from, requested_to)

    return {
        "productId": product_id,
        "from": requested_from.isoformat(),
        "to": requested_to.isoformat(),
        **availability,
    }


@router.get("/products/{product_id}/free-streak")
async def get_product_free_streak(product_id: int, year: int = Query()):
    if year < 1:
        raise HTTPException(status_code=400, detail="year must be a positive integer")

    return {
        "productId": product_id,
        "year": year,
        "longestFreeStreak": await product_free_streak(product_id, year),
    }
