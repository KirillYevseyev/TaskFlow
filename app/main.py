from fastapi import FastAPI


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
