"""ORM model cho bảng school_years."""

from datetime import date

from sqlalchemy import BigInteger, Date, Identity, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class SchoolYear(Base):
    """Lưu năm học và mốc ngày 01/09 để tính tuổi tuyển sinh."""

    __tablename__ = "school_years"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(9), unique=True, nullable=False)
    admission_date: Mapped[date] = mapped_column(Date, nullable=False)
