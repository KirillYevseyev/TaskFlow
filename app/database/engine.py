from sqlmodel import SQLModel, Session, create_engine
from typing import Iterator
from ..models import user
from ..core.config import Config


config = Config.load()

engine = create_engine(config.db.url, echo=config.db.echo_enabled)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
