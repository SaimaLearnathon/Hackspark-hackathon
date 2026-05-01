from fastapi import FastAPI

from database import init_db
from routers.status import router as status_router
from routers.users import router as users_router

app = FastAPI()

app.include_router(status_router)
app.include_router(users_router)


@app.on_event("startup")
def startup():
    init_db()
