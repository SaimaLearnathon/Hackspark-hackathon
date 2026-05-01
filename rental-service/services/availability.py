from datetime import date, timedelta

from central_api import fetch_from_central_api
from utils.dates import rental_date


async def fetch_all_product_rentals(product_id: int):
    page = 1
    rentals = []

    while True:
        response = await fetch_from_central_api(
            "/api/data/rentals",
            {"product_id": product_id, "page": page, "limit": 100},
        )

        rentals.extend(response.get("data", []))

        total_pages = response.get("totalPages")
        if total_pages is None:
            total = response.get("total", len(rentals))
            total_pages = max(1, (total + 99) // 100)

        if page >= total_pages:
            break

        page += 1

    return rentals


def rental_intervals(rentals):
    return [
        {
            "start": rental_date(rental["rentalStart"]),
            "end": rental_date(rental["rentalEnd"]),
        }
        for rental in rentals
        if rental.get("rentalStart") and rental.get("rentalEnd")
    ]


def merge_intervals(intervals):
    if not intervals:
        return []

    intervals.sort(key=lambda item: item["start"])
    merged = [intervals[0]]

    for interval in intervals[1:]:
        current = merged[-1]
        if interval["start"] <= current["end"] + timedelta(days=1):
            current["end"] = max(current["end"], interval["end"])
        else:
            merged.append(interval)

    return merged


def overlaps(interval, requested_from, requested_to):
    return interval["start"] <= requested_to and interval["end"] >= requested_from


def calculate_free_windows(conflicting_busy, requested_from, requested_to):
    free_windows = []
    cursor = requested_from

    for interval in conflicting_busy:
        busy_start = max(interval["start"], requested_from)
        busy_end = min(interval["end"], requested_to)

        if cursor < busy_start:
            free_windows.append(
                {
                    "start": cursor.isoformat(),
                    "end": (busy_start - timedelta(days=1)).isoformat(),
                }
            )

        cursor = max(cursor, busy_end + timedelta(days=1))

    if cursor <= requested_to:
        free_windows.append({"start": cursor.isoformat(), "end": requested_to.isoformat()})

    return free_windows


def clip_intervals_to_range(intervals, range_start, range_end):
    clipped = []

    for interval in intervals:
        start = max(interval["start"], range_start)
        end = min(interval["end"], range_end)
        if start <= end:
            clipped.append({"start": start, "end": end})

    return clipped


def days_between(start, end):
    return (end - start).days + 1


def longest_free_window(merged_busy, range_start, range_end):
    best = None
    cursor = range_start

    for interval in merged_busy:
        if cursor < interval["start"]:
            candidate = {
                "from": cursor,
                "to": interval["start"] - timedelta(days=1),
            }
            if best is None or days_between(candidate["from"], candidate["to"]) > days_between(best["from"], best["to"]):
                best = candidate

        cursor = max(cursor, interval["end"] + timedelta(days=1))

    if cursor <= range_end:
        candidate = {"from": cursor, "to": range_end}
        if best is None or days_between(candidate["from"], candidate["to"]) > days_between(best["from"], best["to"]):
            best = candidate

    if best is None:
        return {"from": None, "to": None, "days": 0}

    return {
        "from": best["from"].isoformat(),
        "to": best["to"].isoformat(),
        "days": days_between(best["from"], best["to"]),
    }


async def product_free_streak(product_id: int, year: int):
    year_start = date(year, 1, 1)
    year_end = date(year, 12, 31)
    rentals = await fetch_all_product_rentals(product_id)
    intervals = clip_intervals_to_range(rental_intervals(rentals), year_start, year_end)
    merged_busy = merge_intervals(intervals)
    return longest_free_window(merged_busy, year_start, year_end)


async def product_availability(product_id: int, requested_from, requested_to):
    rentals = await fetch_all_product_rentals(product_id)
    merged_busy = merge_intervals(rental_intervals(rentals))
    conflicting_busy = [
        interval for interval in merged_busy if overlaps(interval, requested_from, requested_to)
    ]

    return {
        "available": len(conflicting_busy) == 0,
        "busyPeriods": [
            {"start": interval["start"].isoformat(), "end": interval["end"].isoformat()}
            for interval in conflicting_busy
        ],
        "freeWindows": calculate_free_windows(conflicting_busy, requested_from, requested_to),
    }
