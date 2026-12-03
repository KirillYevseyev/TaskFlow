import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Column, UUID, DateTime
from pydantic import EmailStr
from ..core.datetime_utils import get_utc_now


class UserModel(SQLModel, table=True):
    id: uuid.UUID = Field(
        primary_key=True,
        default_factory=uuid.uuid4,
        # sa_type=Column(UUID, unique=True)
    )
    email: EmailStr = Field(
        unique=True,
        nullable=False
    )
    username: str = Field(
        unique=True,
        nullable=False
    )
    hashed_password: str
    full_name: str | None = None
    is_active: bool = True
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True),
        nullable=False
    )


class CreateUserModel(SQLModel):
    email: EmailStr = Field(
        unique=True,
        nullable=False
    )
    username: str = Field(
        unique=True,
        nullable=False
    )
    password: str | None
    full_name: str | None = None


class UpdateUserModel(SQLModel):
    password: str | None = None
    full_name: str | None = None
