import pytest
import secrets
from uuid import uuid4
from fastapi import APIRouter, Depends, status, HTTPException

from app.core.dependencies import get_current_user, require_role
from app.models.user import UserModel
from app.models.auth import AccessRole
from app.core.jwt import create_access_token
from app.core.config import JWTConfig


jwt_config = JWTConfig()
router = APIRouter()


@router.get("/test-current-user", response_model=dict)
def current_user_endpoint(current_user: UserModel = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "username": current_user.username
    }


@router.get("/test-admin", response_model=dict, status_code=status.HTTP_200_OK)
def admin_endpoint(user_role: AccessRole = Depends(require_role)):
    if user_role == AccessRole.ADMIN:
        return {"message": "Admin access granted"}

    raise HTTPException(
        status.HTTP_403_FORBIDDEN, 
        detail="Access denied"
    )



def test_get_current_user(client, users):
    user = users[0]

    access_token = create_access_token(
        user.id,
        AccessRole.USER,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm
    )

    response = client.request(
        "GET", 
        "/test-current-user", 
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == str(user.id)
    assert response.json()["username"] == user.username
    assert "hashed_password" not in response.json()


def test_get_current_user_without_authorization(client):
    response = client.request("GET", "/test-current-user")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"
    assert response.headers["www-authenticate"] == "Bearer"


def test_get_current_user_with_invalid_token(client):
    access_token = secrets.token_urlsafe(32)
    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"
    assert response.headers["www-authenticate"] == "Bearer"


def test_get_current_user_with_expired_token(client, users):
    user = users[0]
    access_token = create_access_token(
        user.id,
        AccessRole.USER,
        -5,
        jwt_config.algorithm
    )

    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "user_id, access_role",
    [
        (uuid4(), "tester"),
        (uuid4(), 42),
        ("42", AccessRole.USER),
        (None, AccessRole.USER)
    ]
)
def test_get_current_user_with_invalid_payload(client, user_id, access_role):
    access_token = create_access_token(
        user_id,
        access_role,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm
    )

    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"
    assert response.headers["www-authenticate"] == "Bearer"


def test_get_current_user_with_nonexistent_id(client, users):
    access_token = create_access_token(
        uuid4(),
        AccessRole.USER,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm
    )

    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid authentication credentials"
    assert response.headers["www-authenticate"] == "Bearer"


# def test_admin_endpoint(client):
#     response = client.request("GET", "/test-admin")
