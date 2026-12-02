from fastapi import FastAPI


app = FastAPI()


@app.get("/")
def home() -> dict:
    return {"message": "Welcome to TaskFlow API!"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
