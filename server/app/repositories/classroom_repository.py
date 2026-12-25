"""Repository truy vấn bảng classrooms."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.classroom import Classroom


class ClassroomRepository:
    """Đóng gói truy vấn SQLAlchemy cho danh mục lớp học."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_by_id(self, classroom_id: int) -> Classroom | None:
        """Tìm lớp học theo khóa chính."""
        return self._db.get(Classroom, classroom_id)

    def get_for_update(self, classroom_id: int) -> Classroom | None:
        """Khóa bản ghi lớp học bằng SELECT ... FOR UPDATE."""
        return self._db.scalar(
            select(Classroom).where(Classroom.id == classroom_id).with_for_update()
        )

    def get_by_year_and_name(self, school_year_id: int, name: str) -> Classroom | None:
        """Tìm lớp học theo cặp năm học và tên lớp duy nhất."""
        return self._db.scalar(
            select(Classroom).where(
                Classroom.school_year_id == school_year_id,
                Classroom.name == name,
            )
        )

    def list_all(
        self,
        *,
        school_year_id: int | None = None,
        classroom_ids: Sequence[int] | None = None,
    ) -> Sequence[Classroom]:
        """Liệt kê danh sách lớp theo tên, có thể lọc theo năm học và tập mã lớp."""
        stmt = select(Classroom)
        if school_year_id is not None:
            stmt = stmt.where(Classroom.school_year_id == school_year_id)
        if classroom_ids is not None:
            if not classroom_ids:
                return []
            stmt = stmt.where(Classroom.id.in_(classroom_ids))
        return self._db.scalars(stmt.order_by(Classroom.name)).all()

    def add(self, classroom: Classroom) -> Classroom:
        """Thêm lớp mới và flush lấy id (không commit)."""
        self._db.add(classroom)
        self._db.flush()
        return classroom

    def delete(self, classroom: Classroom) -> None:
        """Xóa bản ghi lớp học khỏi session (không commit)."""
        self._db.delete(classroom)
        self._db.flush()
