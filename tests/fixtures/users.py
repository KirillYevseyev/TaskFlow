import pytest
import secrets
from typing import List

from app.models.user import UserModel
from app.models.enums import AccessRole
from app.schemas.user import UserReadModel
from app.core.security import get_password_hash


@pytest.fixture(scope="session")
def user_passwords() -> dict[str, str]:
    return {
        "tester": secrets.token_urlsafe(16)[:16],
        "admin": secrets.token_urlsafe(16)[:16],
        "user": secrets.token_urlsafe(16)[:16],
        "app_admin": secrets.token_urlsafe(16)[:16]
    }


@pytest.fixture
def users(session, user_passwords) -> List[UserReadModel]:
    users = [
        UserModel(
            email="tester@test.com",
            username="tester",
            hashed_password=get_password_hash(user_passwords["tester"]),
            full_name="Dev Tester",
            access_role=AccessRole.MANAGER
        ),
        UserModel(
            email="admin@test.com",
            username="admin",
            hashed_password=get_password_hash(user_passwords["admin"]),
            full_name="Dev Admin",
            access_role=AccessRole.ADMIN
        ),
        UserModel(
            email="user@test.com",
            username="user",
            hashed_password=get_password_hash(user_passwords["user"]),
            full_name="Dev User",
            access_role=AccessRole.USER
        )
    ]

    session.add_all(users)
    session.commit()

    for user in users:
        session.refresh(user)

    return [UserReadModel.model_validate(user) for user in users]


@pytest.fixture
def admin(users):
    return next(u for u in users if u.username == "admin")


@pytest.fixture(scope="function")
def create_user_payload():
    payload = {
        "email": "new_user@test.com",
        "username": "new_user",
        "password": "password",
        "full_name": "New User"
    }
    return payload


@pytest.fixture
def update_user_payload():
    payload = {
        "full_name": "New FullName",
        "password": "newpassword"
    }
    return payload


@pytest.fixture(scope="session")
def unexistent_username():
    return "unexistent_user"


@pytest.fixture(scope="session")
def unexistent_password():
    return "unexistent"
