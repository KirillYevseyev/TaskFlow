from enum import StrEnum


class TokenType(StrEnum):
    BEARER = "bearer"
    REFRESH = "refresh"


class AccessRole(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"
