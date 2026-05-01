import re
from datetime import date

import httpx

from config import ANALYTICS_SERVICE_URL, CENTRAL_API_TOKEN, CENTRAL_API_URL, RENTAL_SERVICE_URL, USER_SERVICE_URL
from grpc_client import get_recommendations_grpc


RENTPI_KEYWORDS = [
    "rental",
    "rentals",
    "product",
    "products",
    "category",
    "categories",
    "price",
    "discount",
    "available",
    "availability",
    "renter",
    "owner",
    "rentpi",
    "booking",
    "gear",
    "surge",
    "peak",
    "trending",
    "recommendation",
    "recommendations",
    "busiest",
    "free",
    "streak",
]


def is_on_topic(message: str):
    lower = message.lower()
    return any(keyword in lower for keyword in RENTPI_KEYWORDS)


async def build_context(message: str):
    lower = message.lower()

    if "availability" in lower or "available" in lower:
        return await availability_context(message)
    if "discount" in lower:
        return await discount_context(message)
    if "surge" in lower:
        return await surge_context(message)
    if "peak" in lower:
        return await peak_context(message)
    if "recommend" in lower or "trending" in lower:
        return await recommendations_context(message)
    if ("category" in lower or "categories" in lower) and ("most" in lower or "top" in lower):
        return await global_category_context()
    if "category" in lower or "categories" in lower:
        return await top_categories_context(message)
    if "busiest" in lower:
        return await busiest_context(message)

    return await recommendations_context(message)


async def get_json(base_url: str, path: str, params: dict | None = None):
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(f"{base_url.rstrip('/')}{path}", params=params)
        response.raise_for_status()
        return response.json()


async def get_central_json(path: str, params: dict | None = None):
    headers = {"Authorization": f"Bearer {CENTRAL_API_TOKEN}"} if CENTRAL_API_TOKEN else {}
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(
            f"{CENTRAL_API_URL.rstrip('/')}{path}",
            params=params,
            headers=headers,
        )
        response.raise_for_status()
        return response.json()


async def availability_context(message: str):
    product_id = first_int(message, default=42)
    from_date = first_date(message, default="2024-03-01")
    to_date = second_date(message, default="2024-03-14")
    data = await get_json(
        RENTAL_SERVICE_URL,
        f"/rentals/products/{product_id}/availability",
        {"from": from_date, "to": to_date},
    )
    return f"Availability result: {data}"


async def discount_context(message: str):
    user_id = first_int(message, default=42)
    data = await get_json(USER_SERVICE_URL, f"/users/{user_id}/discount")
    return f"Discount result: {data}"


async def surge_context(message: str):
    month = first_month(message, default="2024-03")
    data = await get_json(ANALYTICS_SERVICE_URL, "/analytics/surge-days", {"month": month})
    return f"Surge days result: {data}"


async def peak_context(message: str):
    months = all_months(message)
    from_month = months[0] if months else "2024-01"
    to_month = months[1] if len(months) > 1 else "2024-06"
    data = await get_json(
        ANALYTICS_SERVICE_URL,
        "/analytics/peak-window",
        {"from": from_month, "to": to_month},
    )
    return f"Peak rental window result: {data}"


async def recommendations_context(message: str):
    target_date = first_date(message, default=date.today().isoformat())
    try:
        data = await get_recommendations_grpc(target_date, 5)
    except Exception:
        data = await get_json(
            ANALYTICS_SERVICE_URL,
            "/analytics/recommendations",
            {"date": target_date, "limit": 5},
        )
    return f"Seasonal recommendations result: {data}"


async def top_categories_context(message: str):
    user_id = first_int(message, default=101)
    data = await get_json(
        RENTAL_SERVICE_URL,
        f"/rentals/users/{user_id}/top-categories",
        {"k": 5},
    )
    return f"Top categories result: {data}"


async def global_category_context():
    data = await get_central_json("/api/data/rentals/stats", {"group_by": "category"})
    categories = data.get("data", [])
    if not categories:
        return "Most rented category result: no category rental stats were available."

    best = max(categories, key=lambda item: item.get("rental_count", 0))
    return f"Most rented category result: {best}. Full category stats: {categories[:10]}"


async def busiest_context(message: str):
    months = all_months(message)
    from_month = months[0] if months else "2024-01"
    to_month = months[1] if len(months) > 1 else "2024-06"
    data = await get_json(
        RENTAL_SERVICE_URL,
        "/rentals/kth-busiest-date",
        {"from": from_month, "to": to_month, "k": first_int(message, default=3)},
    )
    return f"Kth busiest date result: {data}"


def first_int(value: str, default: int):
    match = re.search(r"\b\d+\b", value)
    return int(match.group(0)) if match else default


def all_dates(value: str):
    return re.findall(r"\b\d{4}-\d{2}-\d{2}\b", value)


def first_date(value: str, default: str):
    dates = all_dates(value)
    return dates[0] if dates else default


def second_date(value: str, default: str):
    dates = all_dates(value)
    return dates[1] if len(dates) > 1 else default


def all_months(value: str):
    return re.findall(r"\b\d{4}-\d{2}\b", value)


def first_month(value: str, default: str):
    months = all_months(value)
    return months[0] if months else default
