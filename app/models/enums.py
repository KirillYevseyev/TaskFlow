from enum import StrEnum


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class AccessRole(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"
