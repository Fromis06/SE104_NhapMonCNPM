"""Repository truy vấn bảng teaching_assignments."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.teaching_assignment import TeachingAssignment


class TeachingAssignmentRepository:
    """Đóng gói truy vấn phân công giảng dạy của giáo viên."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def list_by_user(self, user_id: int) -> Sequence[TeachingAssignment]:
        """Lấy toàn bộ bản ghi phân công theo mã giáo viên."""
        return self._db.scalars(
            select(TeachingAssignment)
            .where(TeachingAssignment.user_id == user_id)
            .order_by(TeachingAssignment.id)
        ).all()

    def list_classroom_ids_by_user(self, user_id: int) -> list[int]:
        """Lấy danh sách mã lớp mà giáo viên được phân công giảng dạy."""
        return list(
            self._db.scalars(
                select(TeachingAssignment.classroom_id)
                .where(TeachingAssignment.user_id == user_id)
                .distinct()
            ).all()
        )

    def exists_for_user(
        self, user_id: int, classroom_id: int, subject_id: int | None = None
    ) -> bool:
        """Kiểm tra giáo viên có được phân công tại lớp (và môn tùy chọn) hay không."""
        stmt = select(TeachingAssignment.id).where(
            TeachingAssignment.user_id == user_id,
            TeachingAssignment.classroom_id == classroom_id,
        )
        if subject_id is not None:
            stmt = stmt.where(TeachingAssignment.subject_id == subject_id)
        return self._db.scalar(stmt.limit(1)) is not None

    def exists_for_classroom(self, classroom_id: int) -> bool:
        """Kiểm tra lớp học đã có phân công giảng dạy nào chưa."""
        return (
            self._db.scalar(
                select(TeachingAssignment.id)
                .where(TeachingAssignment.classroom_id == classroom_id)
                .limit(1)
            )
            is not None
        )
