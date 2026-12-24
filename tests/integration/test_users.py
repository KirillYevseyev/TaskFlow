import pytest
from fastapi import status
from sqlmodel import select
from uuid import UUID, uuid4

from app.models.user import UserModel, UserReadModel
from app.core.security import verify_password
from tests.helpers.user_utils import generate_unexisting_uuid
from app.models.auth import AccessRole


def test_create_user(client, session):
    payload = {
        "email": "tester@test.com",
        "username": "tester",
        "password": "t3sT3R",
        "full_name": "Dev Tester"
    }

    response = client.request("POST", "/api/v1/users", json=payload)

    assert response.status_code == status.HTTP_201_CREATED

    data = response.json()

    assert data["email"] == payload["email"]
    assert data["username"] == payload["username"]
    assert data["full_name"] == payload["full_name"]
    assert "password" not in data
    assert "hashed_password" not in data
    assert data["access_role"] == AccessRole.USER.value

    query = select(UserModel).where(UserModel.id == UUID(data["id"]))
    user = session.exec(query).first()

    assert user is not None
    assert user.email == payload["email"]
    assert user.username == payload["username"]
    assert user.full_name == payload["full_name"]
    assert verify_password(payload["password"], user.hashed_password)
    assert user.access_role == AccessRole.USER


@pytest.mark.parametrize(
        "email",
        ["test@test@com", "test@test_com", "test", ""]
)
def test_create_user_with_invalid_email(client, create_user_payload, email):
    create_user_payload["email"] = email
    response = client.request("POST", "/api/v1/users/", json=create_user_payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.parametrize(
        "password",
        ["12345", "asdfasdfasdfasdfasdfasdf", ""]
)
def test_create_user_with_invalid_password(client, create_user_payload, password):
    create_user_payload["password"] = password
    response = client.request("POST", "/api/v1/users/", json=create_user_payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.parametrize(
        "replace_field", 
        [
            {"email": None},
            {"username": None},
            {"password": None}            
        ]
)
def test_create_user_with_null_required_field(client, create_user_payload, replace_field):
    for k, v in replace_field.items():
        create_user_payload[k] = v

    response = client.request("POST", "/api/v1/users/", json=create_user_payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


@pytest.mark.parametrize("new_user_name", ["user", "tester", "admin"])
def test_create_user_with_taken_username(client, users, new_user_name):
    payload = {
        "email": "new_user@test.com",
        "username": new_user_name,
        "password": "password",
        "full_name": "New User"
    }

    response = client.request("POST", "/api/v1/users/", json=payload)
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.parametrize("new_email", ["user@test.com", "tester@test.com", "admin@test.com"])
def test_create_user_with_taken_email(client, users, new_email):
    payload = {
        "email": new_email,
        "username": "new_user_name",
        "password": "password",
        "full_name": "New User"
    }

    response = client.request("POST", "/api/v1/users/", json=payload)
    assert response.status_code == status.HTTP_409_CONFLICT


def test_get_user(client, users):
    user = users[0]
    response = client.request("GET", f"/api/v1/users/{user.id}")
    assert response.status_code == status.HTTP_200_OK
    
    data = UserReadModel(**response.json())
    assert data == user


def test_get_all_users(client, users):
    response = client.request("GET", f"/api/v1/users")

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert [UserReadModel(**d) for d in data] == users


@pytest.mark.parametrize(
        "limit",
        [1, 2, 3, 5, 10]
)
def test_get_all_users_with_limit(client, users, limit):
    response = client.request("GET", f"/api/v1/users/?limit={limit}")

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert len(data) == min(limit, len(users))


@pytest.mark.parametrize(
        "limit",
        [0, -1, None, "", "asdf"]
)
def test_get_all_users_with_invalid_limit(client, users, limit):
    response = client.request("GET", f"/api/v1/users/?limit={limit}")

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_get_nonexistent_user(client, users):
    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )

    response = client.request("GET", f"/api/v1/users/{user_id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_delete_user(client, users, session):
    user = users[0]
    response = client.request("DELETE", f"/api/v1/users/{user.id}")
    assert response.status_code == status.HTTP_204_NO_CONTENT

    data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert data is None
    

def test_delete_nonexistent_user(client, users):
    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )
    response = client.request("DELETE", f"/api/v1/users/{user_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_update_user(client, users, session, update_user_payload, user_passwords):
    user_id = users[0].id

    old_user_data = session.exec(
            select(UserModel).where(UserModel.id == user_id)
        ).first().model_dump()

    response = client.request("PATCH", f"/api/v1/users/{user_id}", json=update_user_payload)
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    assert data["full_name"] == update_user_payload["full_name"]
    assert "password" not in data
    assert "hashed_password" not in data

    new_user_data = session.exec(
        select(UserModel).where(UserModel.id == user_id)
    ).first()

    assert new_user_data is not None
    assert verify_password(update_user_payload["password"], new_user_data.hashed_password)
    assert not verify_password(user_passwords[new_user_data.username], new_user_data.hashed_password)


@pytest.mark.parametrize(
        "password",
        ["12345", "asdfasdfasdfasdfasdfasdf", ""]
)
def test_update_user_with_invalid_password(client, users, update_user_payload, password):
    user_id = users[0].id
    update_user_payload["password"] = password
    response = client.request("PATCH", f"/api/v1/users/{user_id}", json=update_user_payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_nonexistent_user(client, users, update_user_payload):
    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )
    response = client.request("PATCH", f"/api/v1/users/{user_id}", json=update_user_payload)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize("access_role", (AccessRole.ADMIN, AccessRole.MANAGER))
def test_create_user_with_management_access_role(client, session, create_user_payload, access_role):
    create_user_payload["access_role"] = access_role

    response = client.request("POST", "/api/v1/users", json=create_user_payload)

    assert response.status_code == status.HTTP_201_CREATED

    user_data = response.json()

    assert user_data["access_role"] == AccessRole.USER.value

    user = session.exec(
        select(UserModel)
        .where(UserModel.id == user_data["id"])
    ).first()

    assert user is not None
    assert user.access_role == AccessRole.USER


@pytest.mark.parametrize("access_role", (AccessRole.ADMIN, AccessRole.MANAGER))
def test_update_user_with_management_access_role(client, users, session, 
                                                 update_user_payload, access_role):
    user = next(u for u in users if u.username == "user")

    assert user is not None
        
    update_user_payload["access_role"] = access_role

    response = client.request(
        "PATCH",
        f"/api/v1/users/{user.id}",
        json=update_user_payload
    )

    assert response.status_code == status.HTTP_200_OK

    user_data = response.json()

    assert user_data["access_role"] == AccessRole.USER.value

    user = session.exec(
        select(UserModel)
        .where(UserModel.username == "user")
    ).first()

    assert user is not None
    assert user.access_role == AccessRole.USER
