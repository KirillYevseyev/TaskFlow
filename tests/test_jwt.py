import pytest
import jwt
from datetime import datetime, timezone
from uuid import uuid4, UUID
from unittest.mock import ANY

from app.core.jwt import create_access_token
from app.models.auth import AccessRole
from app.core.config import get_test_config


jwt_config = get_test_config().jwt


def test_jwt_return_type():
    access_token = create_access_token(
        uuid4(), 
        AccessRole.USER, 
        jwt_config.access_token_expire_minutes, 
        jwt_config.algorithm,
        jwt_config.secret_key
    )
    
    assert isinstance(access_token, str)


@pytest.mark.parametrize(
        "user_id, role",
        [
            (uuid4(), AccessRole.USER),
            (uuid4(), AccessRole.ADMIN),
            (uuid4(), AccessRole.MANAGER)
        ]
)
def test_jwt_decode(user_id: UUID, role: AccessRole):
    access_token = create_access_token(
        user_id, 
        role, 
        jwt_config.access_token_expire_minutes, 
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    token_creation_time = datetime.now(tz=timezone.utc)

    data = jwt.decode(
        access_token, 
        jwt_config.secret_key,
        algorithms=[jwt_config.algorithm]
    )

    assert data == {
        "sub": str(user_id),
        "role": role,
        "iat": ANY,
        "exp": ANY      
    }


    assert data["exp"] > data["iat"]
    assert data["iat"] <= token_creation_time.timestamp()


def test_expired_token():
    access_token = create_access_token(
        uuid4(), 
        AccessRole.USER,
        -5,
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        jwt.decode(
            access_token,
            jwt_config.secret_key,
            algorithms=[jwt_config.algorithm]
        )
