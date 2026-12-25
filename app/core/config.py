from typing import Literal
from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from sqlalchemy import URL


class DatabaseConfig(BaseSettings):    
    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        extra="ignore"
    )

    user: str
    password: str
    name: str
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    echo_enabled: bool = Field(default=False)

    @property
    def url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.name
        )


class JWTConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        extra="ignore"
    )

    secret_key: str
    algorithm: Literal["HS256"]
    access_token_expire_minutes: int = Field(gt=0)

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Secret key can not be empty")

        if len(value.encode("utf-8")) < 32:
            raise ValueError("Secret key must be at least 32 bytes long")
    
        return value


class Config:
    def __init__(
            self, 
            env_path: Path = Path(".env"), 
            env_prefix: str = ""
        ):
        self.db = DatabaseConfig(
            _env_file=env_path, 
            _env_prefix=f"{env_prefix}DATABASE_"
        )
        self.jwt = JWTConfig(
            _env_file=env_path, 
            _env_prefix=f"{env_prefix}JWT_"
        )


@lru_cache
def get_config() -> Config:
    return Config(Path(".env"))


@lru_cache
def get_test_config() -> Config:
    return Config(Path(".env.test"), "TEST_")
