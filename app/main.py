from fastapi import FastAPI
from contextlib import asynccontextmanager
from .routers.user_router import router as user_router
from .database.engine import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="TaskFlow API",
    description="REST API for project and task management",
    version="1.0.0"
)
app.include_router(user_router, prefix="/api/v1/users")


@app.get("/")
def home() -> dict:
    return {"message": "Welcome to TaskFlow API!"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
