import jwt
from pydantic import ValidationError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select

from app.database.engine import get_session
from app.models.user import UserModel
from app.models.auth import JWTPayload, AccessRole
from app.core.config import JWTConfig
from app.core.exceptions import unauthorized_exception


jwt_config = JWTConfig()

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
        session: Session = Depends(get_session), 
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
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
    if allowed_roles is None:
        raise ValueError("Allowed roles can not be empty")

    def check_role(current_user: UserModel = Depends(get_current_user)):    
        for role in allowed_roles:
            if role not in AccessRole:
                raise HTTPException(
                    status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions"
                )

        if current_user.access_role in allowed_roles:
            return current_user

        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

    return check_role
    