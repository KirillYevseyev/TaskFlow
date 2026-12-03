from sqlmodel import SQLModel, Session, create_engine
from typing import Generator
from ..models import user
from ..core.config import DATABASE_URL, DATABASE_ECHO_ENABLED


if DATABASE_URL == "":
    raise NotImplementedError("DATABASE_URL needs to be set")


engine = create_engine(DATABASE_URL, echo=DATABASE_ECHO_ENABLED)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session
