from fastapi import status
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_api_health():
    response = client.request("GET", "/health")
    
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}
