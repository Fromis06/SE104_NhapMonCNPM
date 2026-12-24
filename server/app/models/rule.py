"""ORM model cho bảng rules (cấu hình quy định đơn dòng có version)."""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Rule(Base):
    """Lưu cấu hình quy định hiện hành (tuổi, sĩ số, điểm đạt và version)."""

    __tablename__ = "rules"
    __table_args__ = (
        CheckConstraint("id = 1", name="singleton"),
        CheckConstraint("min_age > 0", name="min_age_positive"),
        CheckConstraint("max_age >= min_age", name="age_range_valid"),
        CheckConstraint("max_size > 0", name="max_size_positive"),
        CheckConstraint("pass_score BETWEEN 0 AND 10", name="pass_score_range"),
        CheckConstraint("version >= 1", name="version_positive"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    min_age: Mapped[int] = mapped_column(Integer, default=15, nullable=False)
    max_age: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    max_size: Mapped[int] = mapped_column(Integer, default=40, nullable=False)
    pass_score: Mapped[Decimal] = mapped_column(
        Numeric(4, 2), default=Decimal("5.00"), nullable=False
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
