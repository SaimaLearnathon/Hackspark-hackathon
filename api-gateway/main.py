import os
import asyncio

from fastapi import FastAPI
import httpx

app = FastAPI()

DOWNSTREAM_SERVICES = {
    "user-service": "USER_SERVICE_URL",
    "rental-service": "RENTAL_SERVICE_URL",
    "analytics-service": "ANALYTICS_SERVICE_URL",
    "agentic-service": "AGENTIC_SERVICE_URL",
}


async def check_service(client: httpx.AsyncClient, service_name: str, env_name: str):
    base_url = os.getenv(env_name)
    if not base_url:
        return service_name, "UNREACHABLE"

    try:
        response = await client.get(f"{base_url.rstrip('/')}/status")
        response.raise_for_status()
        data = response.json()
        return service_name, data.get("status", "UNREACHABLE")
    except Exception:
        return service_name, "UNREACHABLE"


@app.get("/status")
async def status():
    async with httpx.AsyncClient(timeout=2.0) as client:
        results = await asyncio.gather(
            *[
                check_service(client, service_name, env_name)
                for service_name, env_name in DOWNSTREAM_SERVICES.items()
            ]
        )

    return {
        "service": os.getenv("SERVICE_NAME", "api-gateway"),
        "status": "OK",
        "downstream": dict(results),
    }
