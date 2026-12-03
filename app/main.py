from fastapi import FastAPI
from contextlib import asynccontextmanager
from .database.engine import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="TaskFlow API",
    description="REST API for project and task management",
    version="1.0.0"
)


@app.get("/")
def home() -> dict:
    return {"message": "Welcome to TaskFlow API!"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
