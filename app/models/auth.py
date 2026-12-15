from typing import Any
from pydantic import BaseModel, Field, field_validator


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
    message: str
