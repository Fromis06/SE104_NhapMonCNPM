"""ORM model cho bảng students."""

from datetime import date

from sqlalchemy import BigInteger, CheckConstraint, Date, Identity, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Student(Base):
    """Hồ sơ thông tin học sinh theo biểu mẫu BM1."""

    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("gender IN ('Nam', 'Nữ', 'Khác')", name="gender_valid"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    gender: Mapped[str] = mapped_column(String(10), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    address: Mapped[str] = mapped_column(String(300), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
