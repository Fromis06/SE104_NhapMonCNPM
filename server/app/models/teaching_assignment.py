"""ORM model cho bảng teaching_assignments."""

from sqlalchemy import BigInteger, ForeignKey, Identity, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TeachingAssignment(Base):
    """Phân công giảng dạy của giáo viên theo cặp lớp học và môn học."""

    __tablename__ = "teaching_assignments"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "classroom_id",
            "subject_id",
            name="uq_teaching_assignments_user_classroom_subject",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), nullable=False
    )
    classroom_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("classrooms.id"), nullable=False
    )
    subject_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("subjects.id"), nullable=False
    )
