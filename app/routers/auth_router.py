from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.user import UserModel
from app.models.auth import LoginRequest, LoginResponse
from app.models.enums import AccessRole, TokenType
from app.database.engine import get_session
from app.core.security import verify_password
from app.core.jwt import create_access_token
from app.core.dependencies import get_jwt_config
from app.core.config import JWTConfig


router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest, 
    session: Session = Depends(get_session),
    jwt_config: JWTConfig = Depends(get_jwt_config)
):
    user_data = payload.model_dump()

    query = select(UserModel).where(UserModel.username == user_data["username"])
    obj = session.exec(query).first()

    if obj is None or not verify_password(user_data["password"], obj.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")   

    access_token = create_access_token(
        obj.id, 
        obj.access_role,
        jwt_config.access_token_expire_minutes,        
        jwt_config.algorithm,
        jwt_config.secret_key
    )

    response = LoginResponse(
        access_token=access_token,
        token_type=TokenType.BEARER
    )

    return response
