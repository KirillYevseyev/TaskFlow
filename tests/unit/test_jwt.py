import pytest
import jwt
from unittest.mock import ANY
from uuid import uuid4, UUID
from datetime import datetime, timezone

from app.core.jwt import create_access_token
from app.models.enums import AccessRole
from app.core.config import get_test_config


jwt_config = get_test_config().jwt


def test_jwt_return_type(access_token_kwargs):
    access_token = create_access_token(**access_token_kwargs)
    
    assert isinstance(access_token, str)


@pytest.mark.parametrize(
        "role",
        [
            AccessRole.USER,
            AccessRole.ADMIN,
            AccessRole.MANAGER
        ]
)
def test_jwt_decode(role: AccessRole, access_token_kwargs: dict):
    token_creation_time = datetime.now(tz=timezone.utc)
    access_token_kwargs["role"] = role
    access_token = create_access_token(**access_token_kwargs)

    data = jwt.decode(
        access_token, 
        jwt_config.secret_key,
        algorithms=[jwt_config.algorithm]
    )

    assert data == {
        "sub": str(access_token_kwargs["user_id"]),
        "role": role,
        "iat": ANY,
        "exp": ANY      
    }
    assert data["exp"] > data["iat"]
    assert data["iat"] >= int(token_creation_time.timestamp())


def test_expired_token(access_token_kwargs):
    access_token_kwargs["expire_minutes"] = -5
    access_token = create_access_token(**access_token_kwargs)

    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(
            access_token,
            jwt_config.secret_key,
            algorithms=[jwt_config.algorithm]
        )
