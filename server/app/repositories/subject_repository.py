"""Repository truy vấn bảng subjects."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.subject import Subject


class SubjectRepository:
    """Đóng gói truy vấn SQLAlchemy cho danh mục môn học."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_by_id(self, subject_id: int) -> Subject | None:
        """Tìm môn học theo khóa chính."""
        return self._db.get(Subject, subject_id)

    def get_for_update(self, subject_id: int) -> Subject | None:
        """Khóa bản ghi môn học bằng SELECT ... FOR UPDATE."""
        return self._db.scalar(
            select(Subject).where(Subject.id == subject_id).with_for_update()
        )

    def get_by_name(self, name: str) -> Subject | None:
        """Tìm môn học theo tên duy nhất."""
        return self._db.scalar(select(Subject).where(Subject.name == name))

    def list_all(self) -> Sequence[Subject]:
        """Liệt kê toàn bộ môn học theo thứ tự mã định danh."""
        return self._db.scalars(select(Subject).order_by(Subject.id)).all()

    def list_active_ids(self) -> set[int]:
        """Trả về tập hợp mã các môn học đang hoạt động."""
        return set(
            self._db.scalars(
                select(Subject.id).where(Subject.is_active.is_(True))
            ).all()
        )

    def add(self, subject: Subject) -> Subject:
        """Thêm môn học mới và flush lấy id (không commit)."""
        self._db.add(subject)
        self._db.flush()
        return subject
