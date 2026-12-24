"""ORM model cho bảng grades với bất biến miền điểm và làm tròn ROUND_HALF_UP."""

from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Grade(Base):
    """Điểm 15 phút và 1 tiết theo lượt học, môn học và học kỳ (NULL != 0)."""

    __tablename__ = "grades"
    __table_args__ = (
        UniqueConstraint(
            "enrollment_id",
            "subject_id",
            "semester",
            name="uq_grades_enrollment_subject_semester",
        ),
        CheckConstraint("semester IN (1, 2)", name="semester_valid"),
        CheckConstraint("short_score BETWEEN 0 AND 10", name="short_score_range"),
        CheckConstraint("long_score BETWEEN 0 AND 10", name="long_score_range"),
        Index("ix_grades_subject_id_semester", "subject_id", "semester"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    enrollment_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("enrollments.id"), nullable=False
    )
    subject_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("subjects.id"), nullable=False
    )
    semester: Mapped[int] = mapped_column(Integer, nullable=False)
    _short_score: Mapped[Decimal | None] = mapped_column(
        "short_score", Numeric(4, 2), nullable=True
    )
    _long_score: Mapped[Decimal | None] = mapped_column(
        "long_score", Numeric(4, 2), nullable=True
    )

    @property
    def short_score(self) -> Decimal | None:
        """Trả về điểm kiểm tra 15 phút (hoặc None nếu chưa nhập)."""
        return self._short_score

    @property
    def long_score(self) -> Decimal | None:
        """Trả về điểm kiểm tra một tiết (hoặc None nếu chưa nhập)."""
        return self._long_score

    @property
    def average(self) -> Decimal | None:
        """Tính trung bình hệ số 1 và 2, làm tròn ROUND_HALF_UP đến 1 chữ số."""
        if self._short_score is None or self._long_score is None:
            return None
        return ((self._short_score + 2 * self._long_score) / 3).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )

    def replace_scores(self, short: Decimal | None, long: Decimal | None) -> None:
        """Kiểm tra tính hữu hạn và miền [0, 10] trước khi cập nhật hai cột điểm."""
        for score in (short, long):
            if score is not None and (
                not score.is_finite() or not Decimal("0") <= score <= Decimal("10")
            ):
                raise ValueError("Điểm phải nằm trong khoảng từ 0 đến 10.")
        self._short_score = short
        self._long_score = long
