import asyncio
import heapq
import os
from collections import Counter
from datetime import timedelta

from fastapi import FastAPI, HTTPException, Query

from central_api import fetch_from_central_api
from config import SERVICE_NAME
from dates import api_date, dates_for_month, dates_for_months, month_range, parse_date, seasonal_window
from grpc_server import serve_grpc

app = FastAPI()
_daily_counts_cache = {}
_recommendations_cache = {}
RECOMMENDATION_PAGES_PER_WINDOW = int(os.getenv("RECOMMENDATION_PAGES_PER_WINDOW", "5"))


@app.get("/status")
def status():
    return {"service": SERVICE_NAME, "status": "OK"}


@app.on_event("startup")
def log_routes():
    routes = sorted(route.path for route in app.routes if hasattr(route, "path"))
    print(f"Loaded analytics routes: {routes}")


@app.on_event("startup")
async def startup_grpc():
    asyncio.create_task(serve_grpc(recommendations_data))


@app.get("/analytics/peak-window")
async def peak_window(
    from_: str = Query(alias="from"),
    to: str = Query(),
):
    months = month_range(from_, to)
    days = dates_for_months(months)

    if len(days) < 7:
        raise HTTPException(status_code=400, detail="Not enough data for a 7-day window")

    counts = await daily_counts(months)
    values = [counts.get(day, 0) for day in days]

    current_total = sum(values[:7])
    best_total = current_total
    best_start_index = 0

    for index in range(7, len(values)):
        current_total += values[index] - values[index - 7]
        if current_total > best_total:
            best_total = current_total
            best_start_index = index - 6

    start = days[best_start_index]
    end = start + timedelta(days=6)

    return {
        "from": from_,
        "to": to,
        "peakWindow": {
            "from": start.isoformat(),
            "to": end.isoformat(),
            "totalRentals": best_total,
        },
    }


@app.get("/analytics/surge-days")
async def surge_days(month: str = Query()):
    days = dates_for_month(month)
    normalized_month = days[0].strftime("%Y-%m")
    counts = await daily_counts([normalized_month])
    rows = [
        {
            "date": day,
            "count": counts.get(day, 0),
            "nextSurgeDate": None,
            "daysUntil": None,
        }
        for day in days
    ]

    waiting = []
    for index, row in enumerate(rows):
        while waiting and row["count"] > rows[waiting[-1]]["count"]:
            previous_index = waiting.pop()
            previous_day = rows[previous_index]["date"]
            rows[previous_index]["nextSurgeDate"] = row["date"].isoformat()
            rows[previous_index]["daysUntil"] = (row["date"] - previous_day).days

        waiting.append(index)

    return {
        "month": normalized_month,
        "data": [
            {
                "date": row["date"].isoformat(),
                "count": row["count"],
                "nextSurgeDate": row["nextSurgeDate"],
                "daysUntil": row["daysUntil"],
            }
            for row in rows
        ],
    }


@app.get("/analytics/recommendations")
async def recommendations(
    date: str = Query(),
    limit: int = Query(default=10),
):
    return await recommendations_data(date, limit)


async def recommendations_data(date: str, limit: int = 10):
    requested_date = parse_date(date, "date")
    if limit < 1 or limit > 50:
        raise HTTPException(status_code=400, detail="limit must be a positive integer, max 50")

    cache_key = (requested_date.isoformat(), limit)
    if cache_key in _recommendations_cache:
        return _recommendations_cache[cache_key]

    product_counts = Counter()
    for year in (requested_date.year - 1, requested_date.year - 2):
        start, end = seasonal_window(requested_date, year)
        rentals = await fetch_all_rentals(
            {"from": start.isoformat(), "to": end.isoformat()},
            max_pages=RECOMMENDATION_PAGES_PER_WINDOW,
        )
        for rental in rentals:
            product_id = rental.get("productId")
            if product_id:
                product_counts[product_id] += 1

    if not product_counts:
        result = {"date": requested_date.isoformat(), "recommendations": []}
        _recommendations_cache[cache_key] = result
        return result

    top_products = heapq.nlargest(
        limit,
        product_counts.items(),
        key=lambda item: (item[1], -item[0]),
    )
    product_ids = [product_id for product_id, _ in top_products]
    products = await fetch_products_batch(product_ids)

    result = {
        "date": requested_date.isoformat(),
        "recommendations": [
            {
                "productId": product_id,
                "name": products.get(product_id, {}).get("name"),
                "category": products.get(product_id, {}).get("category"),
                "score": score,
            }
            for product_id, score in top_products
        ],
    }
    _recommendations_cache[cache_key] = result
    return result


async def daily_counts(months):
    counts = {}

    for month in months:
        if month in _daily_counts_cache:
            counts.update(_daily_counts_cache[month])
            continue

        month_counts = {}
        response = await fetch_from_central_api(
            "/api/data/rentals/stats",
            {"group_by": "date", "month": month},
        )
        for item in response.get("data", []):
            item_date = item.get("date")
            if item_date:
                month_counts[api_date(item_date)] = item.get("count", 0)

        _daily_counts_cache[month] = month_counts
        counts.update(month_counts)

    return counts


async def fetch_all_rentals(params, max_pages=None):
    page = 1
    rentals = []

    while True:
        response = await fetch_from_central_api(
            "/api/data/rentals",
            {**params, "page": page, "limit": 100},
        )
        rentals.extend(response.get("data", []))

        total_pages = response.get("totalPages")
        if total_pages is None:
            total = response.get("total", len(rentals))
            total_pages = max(1, (total + 99) // 100)

        if max_pages is not None:
            total_pages = min(total_pages, max_pages)

        if page >= total_pages:
            break
        page += 1

    return rentals


async def fetch_products_batch(product_ids):
    products = {}

    for index in range(0, len(product_ids), 50):
        chunk = product_ids[index : index + 50]
        response = await fetch_from_central_api(
            "/api/data/products/batch",
            {"ids": ",".join(str(product_id) for product_id in chunk)},
        )
        for product in response.get("data", []):
            products[product["id"]] = product

    return products
