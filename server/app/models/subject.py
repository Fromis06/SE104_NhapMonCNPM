"""ORM model cho bảng subjects."""

from sqlalchemy import BigInteger, Boolean, Identity, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Subject(Base):
    """Danh mục môn học; hỗ trợ ngừng sử dụng nhưng vẫn bảo toàn điểm cũ."""

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, server_default=text("true"), nullable=False
    )
