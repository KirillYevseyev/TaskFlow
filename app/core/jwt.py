import jwt
from uuid import UUID
from datetime import datetime, timezone, timedelta

from app.core.config import JWTConfig
from app.models.auth import AccessRole


config = JWTConfig()


def create_access_token(user_id: UUID, role: AccessRole, expire_minutes: int, algorithm: str) -> str:
    timestamp = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": timestamp,
        "exp": timestamp + timedelta(minutes=expire_minutes)
    }
    token = jwt.encode(payload, config.secret_key, algorithm=algorithm)
    return token
