from sqlmodel import SQLModel, Field
from pydantic import EmailStr
from uuid import UUID
from datetime import datetime

from app.models.enums import AccessRole


class CreateUserModel(SQLModel):
    email: EmailStr
    username: str
    password: str = Field(min_length=6, max_length=18)
    full_name: str | None = None


class UpdateUserModel(SQLModel):
    password: str | None = Field(default=None, min_length=6, max_length=18)
    full_name: str | None = None


class UserReadModel(SQLModel):
    id: UUID
    email: str
    username: str
    full_name: str | None
    is_active: bool
    created_at: datetime
    access_role: AccessRole