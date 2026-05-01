from fastapi import APIRouter

from config import SERVICE_NAME

router = APIRouter()


@router.get("/status")
def status_endpoint():
    return {"service": SERVICE_NAME, "status": "OK"}
