import heapq

from fastapi import HTTPException

from central_api import fetch_from_central_api
from utils.dates import month_range, rental_date


async def kth_busiest_date(from_month: str, to_month: str, k: int):
    if k < 1:
        raise HTTPException(status_code=400, detail="k must be a positive integer")

    months = month_range(from_month, to_month)
    heap = []
    distinct_dates = 0

    for month in months:
        response = await fetch_from_central_api(
            "/api/data/rentals/stats",
            {"group_by": "date", "month": month},
        )

        for item in response.get("data", []):
            item_date = item.get("date")
            count = item.get("count", 0)
            if not item_date:
                continue

            date_value = rental_date(item_date)
            distinct_dates += 1
            # Keep top k by count desc, then earlier date first on ties.
            key = (count, -date_ordinal(date_value), date_value)
            if len(heap) < k:
                heapq.heappush(heap, key)
            elif key > heap[0]:
                heapq.heapreplace(heap, key)

    if k > distinct_dates:
        raise HTTPException(status_code=404, detail="k exceeds total number of distinct dates")

    count, _, item_date = heap[0]
    return {
        "from": from_month,
        "to": to_month,
        "k": k,
        "date": item_date.isoformat(),
        "rentalCount": count,
    }


def date_ordinal(value):
    return value.year * 10000 + value.month * 100 + value.day
