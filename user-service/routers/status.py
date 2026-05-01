from fastapi import APIRouter

from config import SERVICE_NAME

router = APIRouter()


@router.get("/status")
def service_status():
    return {"service": SERVICE_NAME, "status": "OK"}
