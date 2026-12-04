from uuid import UUID
from typing import List
from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError
from ..models.user import UserModel, CreateUserModel, UpdateUserModel, UserReadModel
from ..core.security import get_password_hash
from ..database.engine import get_session


router = APIRouter()


@router.get("/{user_id}", response_model=UserReadModel)
def get_user(user_id: UUID, session: Session = Depends(get_session)):
    query = select(UserModel).where(UserModel.id == user_id)
    result = session.exec(query).first()

    if not result:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    return result


@router.get("/", response_model=List[UserReadModel])
def get_all_users(limit: int | None = None, session: Session = Depends(get_session)):
    query = select(UserModel).order_by(UserModel.created_at)

    if limit:
        if limit <= 0:
            raise HTTPException(
                status.HTTP_416_RANGE_NOT_SATISFIABLE, 
                detail="Limit parameter can not be zero or negative"
            )
        query = query.limit(limit)

    results = session.exec(query).all()

    return results


@router.post("/", response_model=UserReadModel, status_code=status.HTTP_201_CREATED)
def create_user(payload: CreateUserModel, session: Session = Depends(get_session)):
    user_data = payload.model_dump()
    user_data["hashed_password"] = get_password_hash(user_data["password"])
    obj = UserModel.model_validate(user_data)

    try:
        session.add(obj)
        session.commit()
        session.refresh(obj)
    except IntegrityError as e:        
        session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, detail="User or email already exists")

    return obj


@router.patch("/{user_id}", response_model=UserReadModel)
def update_user(user_id: UUID, payload: UpdateUserModel, session: Session = Depends(get_session)):
    query = select(UserModel).where(UserModel.id == user_id)
    obj = session.exec(query).first()

    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    user_data = payload.model_dump(exclude_unset=True)

    if "password" in user_data and user_data["password"]:
        user_data["hashed_password"] = get_password_hash(user_data["password"])
        user_data.pop("password", None)

    for k, v in user_data.items():
        if v is not None:
            setattr(obj, k, v)

    session.add(obj)
    session.commit()
    session.refresh(obj)

    return obj


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, session: Session = Depends(get_session)):
    query = select(UserModel).where(UserModel.id == user_id)
    obj = session.exec(query).first()

    if not obj:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="User not found")

    session.delete(obj)
    session.commit()

    return
