"""Repository truy vấn bảng school_years."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.school_year import SchoolYear


class SchoolYearRepository:
    """Đóng gói truy vấn SQLAlchemy cho danh mục năm học."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_by_id(self, school_year_id: int) -> SchoolYear | None:
        """Tìm năm học theo khóa chính."""
        return self._db.get(SchoolYear, school_year_id)

    def list_all(self) -> Sequence[SchoolYear]:
        """Liệt kê toàn bộ năm học theo thứ tự mã định danh."""
        return self._db.scalars(select(SchoolYear).order_by(SchoolYear.id)).all()
