import os
import asyncio

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
import httpx

app = FastAPI()



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For the hackathon, allow all
    allow_methods=["*"],
    allow_headers=["*"],
)

DOWNSTREAM_SERVICES = {
    "user-service": "USER_SERVICE_URL",
    "rental-service": "RENTAL_SERVICE_URL",
    "analytics-service": "ANALYTICS_SERVICE_URL",
    "agentic-service": "AGENTIC_SERVICE_URL",
}

SERVICE_DEFAULTS = {
    "USER_SERVICE_URL": "http://localhost:8001",
    "RENTAL_SERVICE_URL": "http://localhost:8002",
    "ANALYTICS_SERVICE_URL": "http://localhost:8003",
    "AGENTIC_SERVICE_URL": "http://localhost:8004",
}


async def check_service(client: httpx.AsyncClient, service_name: str, env_name: str):
    base_url = os.getenv(env_name, SERVICE_DEFAULTS.get(env_name))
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


async def proxy_request(request: Request, base_url: str, prefix: str, path: str = ""):
    target_url = f"{base_url.rstrip('/')}/{prefix}"
    if path:
        target_url = f"{target_url}/{path}"

    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in {"host", "content-length"}
    }

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            upstream = await client.request(
                request.method,
                target_url,
                params=request.query_params,
                content=await request.body(),
                headers=headers,
            )
    except httpx.RequestError as exc:
        return Response(
            content=f'{{"detail":"Downstream service unreachable: {type(exc).__name__}"}}',
            status_code=502,
            media_type="application/json",
        )

    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        media_type=upstream.headers.get("content-type"),
    )


@app.api_route("/users", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_users(request: Request, path: str = ""):
    return await proxy_request(
        request,
        os.getenv("USER_SERVICE_URL", SERVICE_DEFAULTS["USER_SERVICE_URL"]),
        "users",
        path,
    )


@app.api_route("/rentals", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/rentals/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_rentals(request: Request, path: str = ""):
    return await proxy_request(
        request,
        os.getenv("RENTAL_SERVICE_URL", SERVICE_DEFAULTS["RENTAL_SERVICE_URL"]),
        "rentals",
        path,
    )


@app.api_route("/analytics", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/analytics/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_analytics(request: Request, path: str = ""):
    return await proxy_request(
        request,
        os.getenv("ANALYTICS_SERVICE_URL", SERVICE_DEFAULTS["ANALYTICS_SERVICE_URL"]),
        "analytics",
        path,
    )


@app.api_route("/chat", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
@app.api_route("/chat/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_chat(request: Request, path: str = ""):
    return await proxy_request(
        request,
        os.getenv("AGENTIC_SERVICE_URL", SERVICE_DEFAULTS["AGENTIC_SERVICE_URL"]),
        "chat",
        path,
    )
