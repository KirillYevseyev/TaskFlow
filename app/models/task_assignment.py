from uuid import uuid4, UUID
from sqlmodel import SQLModel, Field

from app.models.task import TaskModel
from app.models.user import UserModel


class TaskAssignmentModel(SQLModel, table=True):
    __tablename__ = "task_assignments"

    task_id: UUID = Field(
        primary_key=True,
        foreign_key="tasks.id"
    )
    user_id: UUID = Field(
        primary_key=True,
        foreign_key="users.id"
    )
