import heapq
from collections import Counter

from fastapi import HTTPException

from central_api import fetch_from_central_api


async def fetch_all_user_rentals(user_id: int):
    page = 1
    rentals = []

    while True:
        response = await fetch_from_central_api(
            "/api/data/rentals",
            {"renter_id": user_id, "page": page, "limit": 100},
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


async def top_user_categories(user_id: int, k: int):
    if k < 1:
        raise HTTPException(status_code=400, detail="k must be a positive integer")

    rentals = await fetch_all_user_rentals(user_id)
    if not rentals:
        return {"userId": user_id, "topCategories": []}

    product_ids = list({rental["productId"] for rental in rentals if rental.get("productId")})
    products = await fetch_products_batch(product_ids)
    category_counts = Counter()

    for rental in rentals:
        product = products.get(rental.get("productId"))
        if product and product.get("category"):
            category_counts[product["category"]] += 1

    top_categories = heapq.nlargest(
        k,
        category_counts.items(),
        key=lambda item: (item[1], item[0]),
    )

    return {
        "userId": user_id,
        "topCategories": [
            {"category": category, "rentalCount": count}
            for category, count in top_categories
        ],
    }
