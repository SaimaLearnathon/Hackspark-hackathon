import json

import grpc

from config import ANALYTICS_GRPC_URL


async def get_recommendations_grpc(date: str, limit: int = 5):
    payload = json.dumps({"date": date, "limit": limit}).encode("utf-8")

    async with grpc.aio.insecure_channel(ANALYTICS_GRPC_URL) as channel:
        method = channel.unary_unary(
            "/rentpi.analytics.AnalyticsGrounding/GetRecommendations",
            request_serializer=lambda value: value,
            response_deserializer=lambda value: value,
        )
        response = await method(payload, timeout=60.0)

    return json.loads(response.decode("utf-8"))
