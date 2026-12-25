"""Repository truy vấn bảng students kèm phân trang và lọc phạm vi lớp."""

from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.classroom import Classroom
from app.models.enrollment import Enrollment
from app.models.student import Student
from app.repositories.utils import escape_like


class StudentRepository:
    """Đóng gói truy vấn SQLAlchemy cho hồ sơ học sinh."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_by_id(self, student_id: int) -> Student | None:
        """Tìm học sinh theo khóa chính."""
        return self._db.get(Student, student_id)

    def get_by_code(self, code: str) -> Student | None:
        """Tìm học sinh theo mã học sinh duy nhất."""
        return self._db.scalar(select(Student).where(Student.code == code))

    def add(self, student: Student) -> Student:
        """Thêm hồ sơ học sinh mới và flush lấy id (không commit)."""
        self._db.add(student)
        self._db.flush()
        return student

    def search_paginated(
        self,
        *,
        school_year_id: int,
        classroom_id: int | None,
        allowed_classroom_ids: Sequence[int] | None,
        search: str,
        page: int,
        page_size: int,
    ) -> tuple[int, list[tuple[Student, Enrollment | None, Classroom | None]]]:
        """Truy vấn học sinh kèm lớp trong năm học có lọc, tìm kiếm và phân trang."""
        if allowed_classroom_ids is not None and not allowed_classroom_ids:
            return 0, []

        stmt = (
            select(Student, Enrollment, Classroom)
            .outerjoin(
                Enrollment,
                (Enrollment.student_id == Student.id)
                & (Enrollment.school_year_id == school_year_id),
            )
            .outerjoin(Classroom, Classroom.id == Enrollment.classroom_id)
        )
        if classroom_id is not None:
            stmt = stmt.where(Enrollment.classroom_id == classroom_id)
        if allowed_classroom_ids is not None:
            stmt = stmt.where(Enrollment.classroom_id.in_(allowed_classroom_ids))
        if search:
            pattern = f"%{escape_like(search)}%"
            stmt = stmt.where(
                Student.name.ilike(pattern, escape="\\")
                | Student.code.ilike(pattern, escape="\\")
            )

        total = self._db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self._db.execute(
            stmt.order_by(Student.code).offset((page - 1) * page_size).limit(page_size)
        ).all()
        return total, [(row[0], row[1], row[2]) for row in rows]
