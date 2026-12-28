from uuid import uuid4, UUID
from typing import List, TYPE_CHECKING
from datetime import datetime
from sqlmodel import SQLModel, Field, DateTime, Relationship

from app.core.datetime_utils import get_utc_now
from app.models.user import UserModel

if TYPE_CHECKING:    
    from app.models.task import TaskModel


class ProjectModel(SQLModel, table=True):
    __tablename__ = "projects"

    id: UUID = Field(primary_key=True, default_factory=uuid4)
    name: str = Field(max_length=100)
    description: str | None = None
    owner_id: UUID = Field(
        foreign_key="users.id"
    )
    owner: UserModel = Relationship(
        back_populates="own_projects",
        sa_relationship_kwargs={
            "foreign_keys": "[ProjectModel.owner_id]"
        }
    )
    manager_id: UUID | None = Field(
        default=None, 
        foreign_key="users.id"
    )
    manager: UserModel | None = Relationship(
        back_populates="supervised_projects",
        sa_relationship_kwargs={
            "foreign_keys": "[ProjectModel.manager_id]"
        }
    )
    tasks: List["TaskModel"] = Relationship(
        back_populates="project"
    )
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True)
    )
    updated_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True)
    )
