"""Base ORM và quy ước đặt tên constraint/index thống nhất cho PostgreSQL."""

from datetime import datetime

from sqlalchemy import DateTime, MetaData
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

POSTGRES_NAMING_CONVENTION: dict[str, str] = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Lớp nền dùng chung cho toàn bộ ORM model và metadata Alembic."""

    metadata = MetaData(naming_convention=POSTGRES_NAMING_CONVENTION)


class SoftDeleteMixin:
    """Hỗ trợ xóa mềm có khả năng khôi phục cho bảng hồ sơ khi cần thiết."""

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None, nullable=True
    )
