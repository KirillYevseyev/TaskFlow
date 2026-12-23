from sqlmodel import Session, create_engine
from typing import Iterator
from ..core.config import get_config


config = get_config()
engine = create_engine(config.db.url, echo=config.db.echo_enabled)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
