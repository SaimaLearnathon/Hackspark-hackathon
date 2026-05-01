import asyncio
import json
import os

import grpc


class JsonRecommendationHandler(grpc.GenericRpcHandler):
    def __init__(self, recommendation_func):
        self.recommendation_func = recommendation_func

    def service(self, handler_call_details):
        if handler_call_details.method != "/rentpi.analytics.AnalyticsGrounding/GetRecommendations":
            return None

        return grpc.unary_unary_rpc_method_handler(
            self.get_recommendations,
            request_deserializer=lambda value: value,
            response_serializer=lambda value: value,
        )

    async def get_recommendations(self, request, context):
        try:
            payload = json.loads(request.decode("utf-8"))
            result = await self.recommendation_func(
                date=payload.get("date"),
                limit=int(payload.get("limit", 10)),
            )
            return json.dumps(result).encode("utf-8")
        except Exception as exc:
            await context.abort(grpc.StatusCode.INTERNAL, type(exc).__name__)


async def serve_grpc(recommendation_func):
    port = int(os.getenv("ANALYTICS_GRPC_PORT", "50051"))
    server = grpc.aio.server()
    server.add_generic_rpc_handlers((JsonRecommendationHandler(recommendation_func),))
    server.add_insecure_port(f"[::]:{port}")
    await server.start()
    print(f"Analytics gRPC server listening on {port}")
    await server.wait_for_termination()
