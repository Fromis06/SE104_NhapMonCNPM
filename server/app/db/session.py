"""Quản lý Engine và Session đồng bộ cho SQLAlchemy 2.1 + psycopg 3."""

from collections.abc import Iterator
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_engine() -> Engine:
    """Tạo SQLAlchemy Engine lười với pool_pre_ping bật sẵn."""
    return create_engine(get_settings().database_url, pool_pre_ping=True)


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    """Tạo factory Session đồng bộ gắn với Engine ứng dụng."""
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """Dependency cung cấp một Session cho mỗi request và tự đóng sau khi xong."""
    session_factory = get_session_factory()
    with session_factory() as db:
        yield db
