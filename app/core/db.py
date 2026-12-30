"""Database engine, session factory and declarative base."""
from __future__ import annotations

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import NullPool, QueuePool
from .config import DATABASE_URL

# SQLite requires check_same_thread=False when used across uvicorn/test threads.
connect_args: dict = {}
engine_kwargs: dict = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
    engine_kwargs["pool_pre_ping"] = True
elif os.getenv("DB_USE_NULLPOOL") == "1":
    engine_kwargs["poolclass"] = NullPool
    engine_kwargs["pool_pre_ping"] = True
else:
    engine_kwargs.update(
        {
            "poolclass": QueuePool,
            "pool_size": 2,
            "max_overflow": 3,
            "pool_recycle": 180,
            "pool_timeout": 10,
            "pool_pre_ping": False,
        }
    )

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    **engine_kwargs,
)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Declarative base for all models."""


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
