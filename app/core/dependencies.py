import jwt
from pydantic import ValidationError
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from app.database.engine import get_session
from app.models.user import UserModel
from app.models.auth import JWTPayload
from app.core.config import JWTConfig
from app.core.exceptions import unauthorized_exception


jwt_config = JWTConfig()

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
        session: Session = Depends(get_session), 
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
) -> UserModel:
    print(credentials)
    if credentials is None:
        raise unauthorized_exception()

    try:
        jwt_claims = jwt.decode(
            credentials.credentials, 
            jwt_config.secret_key, 
            [jwt_config.algorithm]
        )        
    except jwt.InvalidTokenError:
        raise unauthorized_exception()

    try:
        payload = JWTPayload.model_validate(jwt_claims)
    except ValidationError:
        raise unauthorized_exception()

    user = session.exec(
        select(UserModel).where(UserModel.id == payload.sub)
    ).first()

    if user is None:
        raise unauthorized_exception("Invalid authentication credentials")

    return user
