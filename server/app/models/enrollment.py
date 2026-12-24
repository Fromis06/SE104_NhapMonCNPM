"""ORM model cho bảng enrollments."""

from sqlalchemy import (
    BigInteger,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Enrollment(Base):
    """Lượt xếp lớp của học sinh theo năm học; ràng buộc một lớp mỗi năm."""

    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint(
            "student_id", "school_year_id", name="uq_enrollments_student_school_year"
        ),
        ForeignKeyConstraint(
            ["classroom_id", "school_year_id"],
            ["classrooms.id", "classrooms.school_year_id"],
            name="fk_enrollments_classroom_school_year",
        ),
        Index("ix_enrollments_classroom_id", "classroom_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id"), nullable=False
    )
    school_year_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    classroom_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
