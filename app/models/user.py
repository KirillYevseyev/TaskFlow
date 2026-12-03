import uuid
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field, Column, UUID, DateTime
from ..core.datetime_utils import get_utc_now


class UserModel(SQLModel, table=True):
    id: uuid.UUID = Field(
        primary_key=True,
        default_factory=uuid.uuid4,
        # sa_type=Column(UUID, unique=True)
    )
    email: str = Field(
        unique=True,
        nullable=False
    )
    username: str = Field(
        unique=True,
        nullable=False
    )
    hashed_password: str = Field(nullable=False)
    full_name: Optional[str] = Field(nullable=True)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True),
        nullable=False
    )


class CreateUserModel(SQLModel):
    email: str = Field(
        unique=True,
        nullable=False
    )
    username: str = Field(
        unique=True,
        nullable=False
    )
    password: str = Field(nullable=False)
    full_name: Optional[str] = Field(nullable=True)


class UpdateUserModel(SQLModel):
    password: Optional[str] = Field(nullable=False, default=None)
    full_name: Optional[str] = Field(nullable=True, default=None)
