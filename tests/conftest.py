import pytest
import secrets
import subprocess
from argparse import Namespace
from typing import Iterator, List
from pathlib import Path
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine, Session, select, delete
from sqlalchemy.engine import make_url
from sqlalchemy.pool import StaticPool
from alembic import command as alembic_command
from alembic.config import Config as AlembiConfig

from app.main import app
from app.models.user import UserModel, CreateUserModel, UserReadModel
from app.models.auth import AccessRole
from app.core.dependencies import get_jwt_config
from app.database.engine import get_session
from app.core.config import get_test_config
from app.core.security import get_password_hash
from tests.test_routes import router as test_router


config = get_test_config()
db_backend_name = config.db.url.get_backend_name()

app.include_router(test_router)


@pytest.fixture
def session(request) -> Iterator[Session]:
    engine = None

    try:
        if db_backend_name == "sqlite":        
            engine = create_engine(
                config.db.url,
                connect_args={
                    "check_same_thread": False
                },
                poolclass=StaticPool
                )
            SQLModel.metadata.create_all(engine)
        elif db_backend_name == "postgresql":
            engine = create_engine(
                config.db.url
            )
            request.getfixturevalue("apply_migrations")
        else:
            raise ValueError("Unsupported SQL backend")
    
        with Session(engine) as session:
            try:
                session.exec(delete(UserModel))
                session.commit()
                yield session
            finally:
                session.rollback()
                session.exec(delete(UserModel))
                session.commit()                
    finally:
        if engine is not None:
            try:
                if db_backend_name == "sqlite":
                    SQLModel.metadata.drop_all(engine)
            finally:
                engine.dispose()


@pytest.fixture(scope="session")
def apply_migrations():
    project_root = Path(__file__).resolve().parent.parent
    alembic_cfg = AlembiConfig(str(project_root / "alembic.ini"))
    alembic_cfg.set_main_option(
        "script_location",
        str(project_root / "migrations")
    )
    alembic_cfg.cmd_opts = Namespace(
        x=["target=test"]
    )

    alembic_command.upgrade(alembic_cfg, "head")
    

@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    def override_get_session() -> Iterator[Session]:
        yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_jwt_config] = lambda: get_test_config().jwt

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.pop(get_session, None)


@pytest.fixture
def user_passwords() -> dict[str, str]:
    return {
        "tester": secrets.token_urlsafe(16)[:16],
        "admin": secrets.token_urlsafe(16)[:16],
        "user": secrets.token_urlsafe(16)[:16]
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
