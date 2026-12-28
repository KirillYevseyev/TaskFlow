import uuid
from typing import List, TYPE_CHECKING
from uuid import UUID
from datetime import datetime
from sqlmodel import SQLModel, Field, DateTime, AutoString, Relationship
from sqlalchemy import Column, Enum

from app.core.datetime_utils import get_utc_now
from app.models.enums import AccessRole

if TYPE_CHECKING:    
    from app.models.project import ProjectModel


class UserModel(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(
        primary_key=True,
        default_factory=uuid.uuid4,
        # sa_type=Column(UUID, unique=True)
    )
    email: str = Field(
        sa_type=AutoString,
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
    # access_role: AccessRole = Field(default=AccessRole.USER)
    access_role: AccessRole = Field(
        default=AccessRole.USER,
        sa_column=Column(
            Enum(
                AccessRole,
                name="access_role",
                values_callable=lambda enum_cls: [
                    member.value for member in enum_cls
                ]
            ),
            nullable=False,
            server_default=AccessRole.USER.value
        )
    )
    own_projects: List["ProjectModel"] = Relationship(
        back_populates="owner",
        sa_relationship_kwargs={
            "foreign_keys": "[ProjectModel.owner_id]"
        }
    )
    supervised_projects: List["ProjectModel"] = Relationship(
        back_populates="manager",
        sa_relationship_kwargs={
            "foreign_keys": "[ProjectModel.manager_id]"
        }
    )
