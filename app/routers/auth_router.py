from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.user import UserModel
from app.models.auth import LoginRequest, LoginResponse, AccessRole, TokenType
from app.database.engine import get_session
from app.core.security import verify_password
from app.core.jwt import create_access_token
from app.core.config import JWTConfig


jwt_config = JWTConfig()

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, session: Session = Depends(get_session)):
    user_data = payload.model_dump()

    query = select(UserModel).where(UserModel.username == user_data["username"])
    obj = session.exec(query).first()

    if obj is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="User not found")

    if not verify_password(user_data["password"], obj.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Incorrect password")

    try:
        access_token = create_access_token(
            obj.username, 
            AccessRole.USER,
            jwt_config.access_token_expire_minutes,
            jwt_config.algorithm
        )
    except:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Incorrect token data")

    response = LoginResponse(
        access_token=access_token,
        token_type=TokenType.ACCESS
    )

    return response
