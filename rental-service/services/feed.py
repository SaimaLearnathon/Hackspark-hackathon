import heapq

from fastapi import HTTPException

from services.availability import fetch_all_product_rentals
from utils.dates import rental_date


def parse_product_ids(value: str):
    if not value:
        raise HTTPException(status_code=400, detail="productIds is required")

    parts = [part.strip() for part in value.split(",") if part.strip()]
    if not parts or len(parts) > 10:
        raise HTTPException(status_code=400, detail="productIds must contain 1-10 comma-separated integers")

    try:
        product_ids = [int(part) for part in parts]
    except ValueError:
        raise HTTPException(status_code=400, detail="productIds must contain 1-10 comma-separated integers")

    return list(dict.fromkeys(product_ids))


async def merged_feed(product_ids, limit: int):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="limit must be a positive integer, max 100")

    streams = []
    for product_id in product_ids:
        rentals = await fetch_all_product_rentals(product_id)
        streams.append(rentals)

    heap = []
    for stream_index, rentals in enumerate(streams):
        if rentals:
            heapq.heappush(
                heap,
                (rental_date(rentals[0]["rentalStart"]), stream_index, 0, rentals[0]),
            )

    feed = []
    while heap and len(feed) < limit:
        _, stream_index, rental_index, rental = heapq.heappop(heap)
        feed.append(
            {
                "rentalId": rental.get("id"),
                "productId": rental.get("productId"),
                "rentalStart": rental.get("rentalStart"),
                "rentalEnd": rental.get("rentalEnd"),
            }
        )

        next_index = rental_index + 1
        if next_index < len(streams[stream_index]):
            next_rental = streams[stream_index][next_index]
            heapq.heappush(
                heap,
                (
                    rental_date(next_rental["rentalStart"]),
                    stream_index,
                    next_index,
                    next_rental,
                ),
            )

    return {
        "productIds": product_ids,
        "limit": limit,
        "feed": feed,
    }
