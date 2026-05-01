from fastapi import FastAPI

from routers.products import router as products_router
from routers.status import router as status_router

app = FastAPI()

app.include_router(status_router)
app.include_router(products_router)
