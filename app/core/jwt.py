import jwt
from uuid import UUID
from datetime import datetime, timezone, timedelta

from app.models.enums import AccessRole


def create_access_token(
        user_id: UUID, 
        role: AccessRole, 
        expire_minutes: int,        
        algorithm: str,
        secret_key: str
) -> str:
    timestamp = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": timestamp,
        "exp": timestamp + timedelta(minutes=expire_minutes)
    }
    token = jwt.encode(payload, secret_key, algorithm=algorithm)
    return token
