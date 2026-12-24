import pytest
import secrets
from uuid import uuid4
from fastapi import status
from sqlmodel import select

from app.models.user import UserModel
from app.models.auth import AccessRole
from app.core.jwt import create_access_token
from app.core.config import get_test_config


jwt_config = get_test_config().jwt


def test_get_current_user(client, users):
    user = users[0]

    access_token = create_access_token(
        user.id,
        AccessRole.USER,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm,
        jwt_config.secret_key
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
        jwt_config.algorithm,
        jwt_config.secret_key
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
        jwt_config.algorithm,
        jwt_config.secret_key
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
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid authentication credentials"
    assert response.headers["www-authenticate"] == "Bearer"


@pytest.mark.parametrize(
    "username",
    ("admin", "tester")
)
def test_management_endpoint(client, users, session, username):
    admin = session.exec(
        select(UserModel)
        .where(UserModel.username == username)
    ).first()

    assert admin is not None
    assert admin.access_role in (AccessRole.ADMIN, AccessRole.MANAGER)

    access_token = create_access_token(
        admin.id,
        admin.access_role,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    response = client.request(
        "GET", 
        "/test-admin",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_200_OK


def test_admin_endpoint_with_user_role(client, users, session):
    user = session.exec(
        select(UserModel)
        .where(UserModel.username == "user")
    ).first()

    assert user is not None
    assert user.access_role == AccessRole.USER

    access_token = create_access_token(
        user.id,
        user.access_role,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    response = client.request(
        "GET", 
        "/test-admin",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Not enough permissions"


def test_admin_endpoint_without_jwt_token(client, users):
    response = client.request("GET", "/test-admin")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"


def test_admin_endpoint_with_expired_jwt_token(client, users):
    user = users[0]
    
    access_token = create_access_token(
        user.id,
        user.access_role,
        -5,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    response = client.request(
        "GET", 
        "/test-admin",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid token"


def test_deleted_user_authorization(client, users, session):
    user = session.exec(
        select(UserModel)
        .where(UserModel.username == "user")
    ).first()

    assert user is not None
    
    access_token = create_access_token(
        user.id,
        user.access_role,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    session.delete(user)
    session.commit()

    response = client.request(
        "GET",
        "/test-current-user",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid authentication credentials"


def test_change_user_role_authorization(client, users, session):
    user = session.exec(
        select(UserModel)
        .where(UserModel.username == "admin")
    ).first()

    assert user is not None

    access_token = create_access_token(
        user.id,
        user.access_role,
        jwt_config.access_token_expire_minutes,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    user.access_role = AccessRole.USER

    session.add(user)
    session.commit()
    session.refresh(user)

    response = client.request(
        "GET",
        "/test-admin",
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Not enough permissions"
