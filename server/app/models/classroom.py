"""ORM model cho bảng classrooms."""

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Classroom(Base):
    """Danh mục lớp học theo năm học và khối lớp (10, 11, 12)."""

    __tablename__ = "classrooms"
    __table_args__ = (
        UniqueConstraint(
            "school_year_id", "name", name="uq_classrooms_school_year_id_name"
        ),
        UniqueConstraint(
            "id", "school_year_id", name="uq_classrooms_id_school_year_id"
        ),
        CheckConstraint("level IN (10, 11, 12)", name="level_valid"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    school_year_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("school_years.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(20), nullable=False)
    level: Mapped[int] = mapped_column(Integer, nullable=False)
