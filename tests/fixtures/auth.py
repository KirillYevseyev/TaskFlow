import pytest
from uuid import uuid4
from typing import Any

from app.models.enums import AccessRole
from app.core.config import get_test_config


jwt_config = get_test_config().jwt


@pytest.fixture(scope="function")
def access_token_kwargs() -> dict[str, Any]:
    return {
        "user_id": uuid4(),
        "role": AccessRole.USER,
        "expire_minutes": jwt_config.access_token_expire_minutes,
        "algorithm": jwt_config.algorithm,
        "secret_key": jwt_config.secret_key
    }
