from fastapi import FastAPI
from sqlalchemy.orm import configure_mappers

from .routers.user_router import router as user_router
from .routers.auth_router import router as auth_router


configure_mappers()

app = FastAPI(
    title="TaskFlow API",
    description="REST API for project and task management",
    version="1.0.0"
)
app.include_router(user_router, prefix="/api/v1/users")
app.include_router(auth_router, prefix="/api/v1/auth")


@app.get("/")
def home() -> dict:
    return {"message": "Welcome to TaskFlow API!"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
