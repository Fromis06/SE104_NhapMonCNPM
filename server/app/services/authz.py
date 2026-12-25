"""Tiện ích kiểm tra phân quyền vai trò/phạm vi và tính điểm học kỳ dùng chung."""

from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError
from app.models.grade import Grade
from app.models.user import User
from app.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)


def ensure_manager(actor: User) -> None:
    """Chặn thao tác quản trị đối với tài khoản không thuộc vai trò Ban quản lý."""
    if actor.role != "manager":
        raise ForbiddenError(
            "Chỉ ban quản lý được thực hiện thao tác này.",
            code="MANAGER_REQUIRED",
        )


def ensure_classroom_access(
    db: Session,
    actor: User,
    classroom_id: int,
    subject_id: int | None = None,
) -> None:
    """Kiểm tra phạm vi lớp (và môn học nếu có) mà giáo viên được phép truy cập."""
    if actor.role == "manager":
        return
    repo = TeachingAssignmentRepository(db)
    if not repo.exists_for_user(actor.id, classroom_id, subject_id):
        raise ForbiddenError(
            "Lớp hoặc môn học nằm ngoài phạm vi phân công giảng dạy.",
            code="ASSIGNMENT_FORBIDDEN",
        )


def compute_semester_average(
    grades_in_semester: Sequence[Grade],
    active_subject_ids: set[int],
) -> Decimal | None:
    """Tính TB học kỳ từ danh sách điểm đã tải theo lô; thiếu môn trả None."""
    required_subjects = set(active_subject_ids)
    required_subjects.update(grade.subject_id for grade in grades_in_semester)
    if not required_subjects:
        return None
    averages: dict[int, Decimal | None] = {
        grade.subject_id: grade.average for grade in grades_in_semester
    }
    total = Decimal("0")
    for subject_id in required_subjects:
        avg = averages.get(subject_id)
        if avg is None:
            return None
        total += avg
    return (total / Decimal(len(required_subjects))).quantize(
        Decimal("0.1"), rounding=ROUND_HALF_UP
    )
