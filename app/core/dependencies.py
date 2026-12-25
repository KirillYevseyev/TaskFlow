import jwt
from pydantic import ValidationError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from app.database.engine import get_session
from app.models.user import UserModel
from app.models.auth import JWTPayload
from app.models.enums import AccessRole
from app.core.config import get_config, JWTConfig
from app.core.exceptions import unauthorized_exception


bearer_scheme = HTTPBearer(auto_error=False)


def get_jwt_config():
    return get_config().jwt


def get_current_user(
        session: Session = Depends(get_session), 
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        jwt_config: JWTConfig = Depends(get_jwt_config)
) -> UserModel:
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


def require_role(*allowed_roles: AccessRole):
    for role in allowed_roles:
        if not isinstance(role, AccessRole):
            raise ValueError("Allowed role should be AccessRole enum")

    if len(allowed_roles) == 0:
        raise ValueError("Allowed roles can not be empty")

    def check_role(current_user: UserModel = Depends(get_current_user)):    
        if current_user.access_role in allowed_roles:
            return current_user

        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return check_role
    