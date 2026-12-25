"""Repository truy vấn bảng grades tối ưu theo lô (chống N+1)."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.student import Student


class GradeRepository:
    """Đóng gói truy vấn SQLAlchemy cho bảng điểm môn học."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def exists_for_enrollment(self, enrollment_id: int) -> bool:
        """Kiểm tra lượt xếp lớp đã có bản ghi điểm nào chưa."""
        return (
            self._db.scalar(
                select(Grade.id).where(Grade.enrollment_id == enrollment_id).limit(1)
            )
            is not None
        )

    def get_by_key(
        self, enrollment_id: int, subject_id: int, semester: int
    ) -> Grade | None:
        """Tìm bản ghi điểm theo khóa tự nhiên (enrollment_id, subject_id, semester)."""
        return self._db.scalar(
            select(Grade).where(
                Grade.enrollment_id == enrollment_id,
                Grade.subject_id == subject_id,
                Grade.semester == semester,
            )
        )

    def list_gradebook(
        self, classroom_id: int, subject_id: int, semester: int
    ) -> list[tuple[Student, Enrollment, Grade | None]]:
        """Lấy toàn bộ bảng điểm BM4 của một lớp chỉ bằng một truy vấn LEFT JOIN."""
        rows = self._db.execute(
            select(Student, Enrollment, Grade)
            .join(Enrollment, Enrollment.student_id == Student.id)
            .outerjoin(
                Grade,
                (Grade.enrollment_id == Enrollment.id)
                & (Grade.subject_id == subject_id)
                & (Grade.semester == semester),
            )
            .where(Enrollment.classroom_id == classroom_id)
            .order_by(Student.code)
        ).all()
        return [(row[0], row[1], row[2]) for row in rows]

    def list_by_enrollment_ids(
        self,
        enrollment_ids: Sequence[int],
        *,
        semester: int | None = None,
        subject_id: int | None = None,
    ) -> Sequence[Grade]:
        """Lấy theo lô bản ghi điểm cho nhiều lượt học nhằm loại bỏ N+1 query."""
        if not enrollment_ids:
            return []
        stmt = select(Grade).where(Grade.enrollment_id.in_(enrollment_ids))
        if semester is not None:
            stmt = stmt.where(Grade.semester == semester)
        if subject_id is not None:
            stmt = stmt.where(Grade.subject_id == subject_id)
        return self._db.scalars(stmt).all()

    def add(self, grade: Grade) -> Grade:
        """Thêm bản ghi điểm mới và flush lấy id (không commit)."""
        self._db.add(grade)
        self._db.flush()
        return grade
