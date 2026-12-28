from enum import StrEnum


class TokenType(StrEnum):
    BEARER = "bearer"
    REFRESH = "refresh"


class AccessRole(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
