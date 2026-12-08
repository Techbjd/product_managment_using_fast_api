"""Database engine, session factory, and declarative base."""

from collections.abc import Generator
from typing import Any

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from server.config.config import settings


class Base(DeclarativeBase):
    """Declarative base shared by every ORM model."""


_engine_kwargs: dict[str, Any] = {
    "pool_pre_ping": True,
    "echo": settings.SQL_ECHO,
}
if not settings.DATABASE_URL.startswith("sqlite"):
    # Pool tuning only applies to real client/server databases.
    _engine_kwargs.update(
        pool_size=5,
        max_overflow=10,
        pool_recycle=1800,
    )

engine = create_engine(settings.DATABASE_URL, **_engine_kwargs)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Yield a request-scoped session and always close it.

    Used as a FastAPI dependency so each request gets its own session and
    connections are returned to the pool even when a handler raises.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
