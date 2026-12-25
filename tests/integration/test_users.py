import pytest
from fastapi import status
from sqlmodel import select
from uuid import UUID, uuid4

from app.models.user import UserModel
from app.schemas.user import UserReadModel
from app.core.security import verify_password
from tests.helpers.user_utils import generate_unexisting_uuid
from app.models.enums import AccessRole
from app.core.jwt import create_access_token


def test_create_user(client, session, create_user_payload):
    payload = create_user_payload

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


@pytest.mark.parametrize("new_username", ["user", "tester", "admin"])
def test_create_user_with_taken_username(client, users, new_username, create_user_payload):
    create_user_payload["username"] = new_username

    response = client.request("POST", "/api/v1/users/", json=create_user_payload)
    
    assert response.status_code == status.HTTP_409_CONFLICT


@pytest.mark.parametrize(
        "new_email", 
        ["user@test.com", "tester@test.com", "admin@test.com"]
)
def test_create_user_with_taken_email(client, users, new_email, create_user_payload):
    create_user_payload["email"] = new_email

    response = client.request("POST", "/api/v1/users/", json=create_user_payload)
    
    assert response.status_code == status.HTTP_409_CONFLICT


def test_get_user_as_admin(client, users, admin, access_token_kwargs):
    user = next(u for u in users if u.access_role == AccessRole.USER)

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users/{user.id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    
    data = UserReadModel(**response.json())
    
    assert data == user


@pytest.mark.parametrize(
        "access_role",
        [AccessRole.USER, AccessRole.MANAGER]
)
def test_get_user_as_non_admin(client, users, access_role, access_token_kwargs):
    requester = next(u for u in users if u.access_role == access_role)
    user = next(u for u in users if u.username != requester.username)

    access_token_kwargs["user_id"] = requester.id
    access_token_kwargs["role"] = requester.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users/{user.id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Permission denied"


def test_get_all_users_as_admin(client, users, access_token_kwargs):
    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)    

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert [UserReadModel(**d) for d in data] == users


@pytest.mark.parametrize(
        "access_role",
        [AccessRole.USER, AccessRole.MANAGER]
)
def test_get_all_users_as_non_admin(client, users, access_role, access_token_kwargs):
    admin = next(u for u in users if u.access_role == access_role)    

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Not enough permissions"


@pytest.mark.parametrize(
        "limit",
        [1, 2, 3, 5, 10]
)
def test_get_all_users_with_limit(client, users, limit, access_token_kwargs):
    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)    
    
    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users/?limit={limit}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_200_OK

    data = response.json()

    assert len(data) == min(limit, len(users))


@pytest.mark.parametrize(
        "limit",
        [0, -1, None, "", "asdf"]
)
def test_get_all_users_with_invalid_limit(client, users, limit, access_token_kwargs):
    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)    
        
    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "GET", 
        f"/api/v1/users/?limit={limit}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_get_nonexistent_user(client, users, access_token_kwargs):
    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )

    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)    
        
    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)
    
    
    response = client.request(
        "GET", 
        f"/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_delete_user_as_admin(client, users, session, access_token_kwargs):
    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)
    user = next(u for u in users if u.access_role != AccessRole.ADMIN)    

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)
    
    response = client.request(
        "DELETE", 
        f"/api/v1/users/{user.id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
    assert response.status_code == status.HTTP_204_NO_CONTENT

    data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert data is None
    

@pytest.mark.parametrize(
        "access_role",
        [AccessRole.USER, AccessRole.MANAGER]
)
def test_delete_user_as_non_admin(client, users, session, access_role, access_token_kwargs):
    user = next(u for u in users if u.access_role == access_role)

    access_token_kwargs["user_id"] = user.id
    access_token_kwargs["role"] = user.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "DELETE", 
        f"/api/v1/users/{user.id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert data is None
    

@pytest.mark.parametrize(
        "access_role",
        [AccessRole.USER, AccessRole.MANAGER]
)
def test_delete_another_user_as_non_admin(client, users, session, access_role, access_token_kwargs):
    requester = next(u for u in users if u.access_role == access_role)
    user = next(u for u in users if u.username != requester.username)

    access_token_kwargs["user_id"] = requester.id
    access_token_kwargs["role"] = requester.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "DELETE", 
        f"/api/v1/users/{user.id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Permission denied"
    
    data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert data is not None


def test_delete_nonexistent_user(client, users, access_token_kwargs):
    admin = next(u for u in users if u.access_role == AccessRole.ADMIN)

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )
    response = client.request(
        "DELETE", 
        f"/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_update_user(client, users, session, update_user_payload, user_passwords, access_token_kwargs):
    user = users[0]

    access_token_kwargs["user_id"] = user.id
    access_token_kwargs["role"] = user.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "PATCH", 
        f"/api/v1/users/{user.id}", 
        json=update_user_payload,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
    assert response.status_code == status.HTTP_200_OK
    
    data = response.json()
    
    assert data["full_name"] == update_user_payload["full_name"]
    assert "password" not in data
    assert "hashed_password" not in data

    new_user_data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert new_user_data is not None
    assert verify_password(update_user_payload["password"], new_user_data.hashed_password)
    assert not verify_password(user_passwords[new_user_data.username], new_user_data.hashed_password)


def test_update_another_user_as_admin(client, users, session, update_user_payload, user_passwords, admin, access_token_kwargs):
    admin = admin
    user = next(u for u in users if u is not admin)

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "PATCH", 
        f"/api/v1/users/{user.id}", 
        json=update_user_payload,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_200_OK
        
    data = response.json()
    
    assert data["full_name"] == update_user_payload["full_name"]
    assert "password" not in data
    assert "hashed_password" not in data

    new_user_data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()

    assert new_user_data is not None
    assert verify_password(update_user_payload["password"], new_user_data.hashed_password)
    assert not verify_password(user_passwords[new_user_data.username], new_user_data.hashed_password)    


def test_update_another_user_as_non_admin(client, users, session, update_user_payload, user_passwords, access_token_kwargs):
    requester = next(u for u in users if u.access_role != AccessRole.ADMIN)
    user = next(u for u in users if u is not requester)

    access_token_kwargs["user_id"] = requester.id
    access_token_kwargs["role"] = requester.access_role
    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "PATCH", 
        f"/api/v1/users/{user.id}", 
        json=update_user_payload,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["detail"] == "Permission denied"

    new_user_data = session.exec(
        select(UserModel).where(UserModel.id == user.id)
    ).first()


@pytest.mark.parametrize(
        "password",
        ["12345", "asdfasdfasdfasdfasdfasdf", ""]
)
def test_update_user_with_invalid_password(client, users, update_user_payload, password, access_token_kwargs):
    user = users[0]
    update_user_payload["password"] = password

    access_token_kwargs["user_id"] = user.id
    access_token_kwargs["role"] = user.access_role
    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "PATCH", 
        f"/api/v1/users/{user.id}", 
        json=update_user_payload,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_nonexistent_user(client, users, update_user_payload, admin, access_token_kwargs):
    user_id = generate_unexisting_uuid(
        [user.id for user in users]
    )

    admin = admin

    access_token_kwargs["user_id"] = admin.id
    access_token_kwargs["role"] = admin.access_role

    access_token = create_access_token(**access_token_kwargs)

    response = client.request(
        "PATCH", 
        f"/api/v1/users/{user_id}", 
        json=update_user_payload,
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    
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


# @pytest.mark.parametrize("access_role", (AccessRole.ADMIN, AccessRole.MANAGER))
# def test_update_user_with_management_access_role(client, users, session, 
#                                                  update_user_payload, access_role):
#     user = next(u for u in users if u.username == "user")

#     assert user is not None
        
#     update_user_payload["access_role"] = access_role

#     response = client.request(
#         "PATCH",
#         f"/api/v1/users/{user.id}",
#         json=update_user_payload
#     )

#     assert response.status_code == status.HTTP_200_OK

#     user_data = response.json()

#     assert user_data["access_role"] == AccessRole.USER.value

#     user = session.exec(
#         select(UserModel)
#         .where(UserModel.username == "user")
#     ).first()

#     assert user is not None
#     assert user.access_role == AccessRole.USER
