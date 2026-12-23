from typing import Any
from enum import Enum, StrEnum
from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=6, max_length=18)

    @field_validator("username", mode="before")
    @classmethod
    def remove_blank_chars(cls: "LoginRequest", value: Any) -> Any:
        if isinstance(value, str):
            return value.strip()
        return value


class LoginResponse(BaseModel):
    # message: str
    access_token: str
    token_type: TokenType    


class AccessRole(str, Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


class JWTPayload(BaseModel):
    sub: UUID
    role: AccessRole | None = Field(default=AccessRole.USER)
    iat: datetime
    exp: datetime
