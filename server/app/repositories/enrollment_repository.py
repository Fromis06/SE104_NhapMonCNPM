"""Repository truy vấn bảng enrollments."""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.enrollment import Enrollment


class EnrollmentRepository:
    """Đóng gói truy vấn SQLAlchemy cho lượt xếp lớp theo năm học."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_for_update(self, enrollment_id: int) -> Enrollment | None:
        """Khóa bản ghi lượt học theo khóa chính."""
        return self._db.scalar(
            select(Enrollment).where(Enrollment.id == enrollment_id).with_for_update()
        )

    def get_by_student_and_year_for_update(
        self, student_id: int, school_year_id: int
    ) -> Enrollment | None:
        """Khóa lượt xếp lớp hiện tại của học sinh trong năm học."""
        return self._db.scalar(
            select(Enrollment)
            .where(
                Enrollment.student_id == student_id,
                Enrollment.school_year_id == school_year_id,
            )
            .with_for_update()
        )

    def count_in_classroom(self, classroom_id: int) -> int:
        """Đếm sĩ số hiện tại của một lớp học."""
        return (
            self._db.scalar(
                select(func.count())
                .select_from(Enrollment)
                .where(Enrollment.classroom_id == classroom_id)
            )
            or 0
        )

    def exists_in_classroom(self, classroom_id: int) -> bool:
        """Kiểm tra lớp học đã có ít nhất một học sinh hay chưa."""
        return (
            self._db.scalar(
                select(Enrollment.id)
                .where(Enrollment.classroom_id == classroom_id)
                .limit(1)
            )
            is not None
        )

    def max_classroom_size(self) -> int:
        """Tính sĩ số lớn nhất hiện có trên toàn bộ các lớp bằng một truy vấn SQL."""
        subq = (
            select(func.count(Enrollment.id).label("cnt"))
            .group_by(Enrollment.classroom_id)
            .subquery()
        )
        return self._db.scalar(select(func.max(subq.c.cnt))) or 0

    def list_by_classroom_ids(
        self, classroom_ids: Sequence[int]
    ) -> Sequence[Enrollment]:
        """Lấy theo lô toàn bộ lượt xếp lớp thuộc danh sách mã lớp (tránh N+1)."""
        if not classroom_ids:
            return []
        return self._db.scalars(
            select(Enrollment).where(Enrollment.classroom_id.in_(classroom_ids))
        ).all()

    def add(self, enrollment: Enrollment) -> Enrollment:
        """Thêm lượt xếp lớp mới và flush lấy id (không commit)."""
        self._db.add(enrollment)
        self._db.flush()
        return enrollment
