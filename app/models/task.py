from uuid import uuid4, UUID
from typing import TYPE_CHECKING
from datetime import datetime
from sqlmodel import SQLModel, Field, DateTime, Relationship

from app.core.datetime_utils import get_utc_now
from app.models.enums import TaskStatus, TaskPriority
from app.models.project import ProjectModel


class TaskModel(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True
    )
    title: str = Field(max_length=150)
    description: str | None = None
    status: TaskStatus
    priority: TaskPriority
    project_id: UUID = Field(
        foreign_key="projects.id"
    )
    project: ProjectModel = Relationship(
        back_populates="tasks"
    )
    created_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True)
    )
    updated_at: datetime = Field(
        default_factory=get_utc_now,
        sa_type=DateTime(timezone=True)
    )
