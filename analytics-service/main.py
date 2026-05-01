import os

from fastapi import FastAPI

app = FastAPI()


@app.get("/status")
def status():
    return {"service": os.getenv("SERVICE_NAME", "analytics-service"), "status": "OK"}
