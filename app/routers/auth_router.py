from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.user import UserModel
from app.models.auth import LoginRequest, LoginResponse
from app.database.engine import get_session
from app.core.security import verify_password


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

    return LoginResponse(message="Login successful")
