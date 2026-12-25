"""Dịch vụ quản lý danh mục lớp học theo QĐ6 (UC06)."""

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models.classroom import Classroom
from app.models.user import User
from app.repositories.classroom_repository import ClassroomRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.school_year_repository import SchoolYearRepository
from app.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.schemas.classroom import ClassroomCreate, ClassroomResponse, ClassroomUpdate
from app.schemas.common import MessageResponse
from app.services.audit_service import AuditService
from app.services.authz import ensure_manager


class ClassroomService:
    """Điều phối tạo, đổi tên và xóa lớp rỗng với bảo vệ dữ liệu liên kết."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo ClassroomService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._years = SchoolYearRepository(db)
        self._classrooms = ClassroomRepository(db)
        self._enrollments = EnrollmentRepository(db)
        self._assignments = TeachingAssignmentRepository(db)
        self._audit = AuditService(db)

    def create(self, payload: ClassroomCreate) -> ClassroomResponse:
        """Tạo mới lớp học trong năm học và khối lớp hợp lệ."""
        ensure_manager(self._actor)
        if self._years.get_by_id(payload.school_year_id) is None:
            raise NotFoundError(
                "Không tìm thấy năm học đã chọn.",
                code="SCHOOL_YEAR_NOT_FOUND",
            )
        if (
            self._classrooms.get_by_year_and_name(payload.school_year_id, payload.name)
            is not None
        ):
            raise ConflictError(
                "Tên lớp đã tồn tại trong năm học này.",
                code="CLASSROOM_ALREADY_EXISTS",
            )
        classroom = Classroom(
            school_year_id=payload.school_year_id,
            name=payload.name,
            level=payload.level,
        )
        self._classrooms.add(classroom)
        self._audit.record(
            self._actor.id,
            "save_class",
            {
                "classroom_id": classroom.id,
                "after": ClassroomResponse.model_validate(classroom).model_dump(),
            },
        )
        self._db.commit()
        return ClassroomResponse.model_validate(classroom)

    def update(self, classroom_id: int, payload: ClassroomUpdate) -> ClassroomResponse:
        """Đổi tên lớp học; từ chối thay đổi khối lớp hoặc năm học."""
        ensure_manager(self._actor)
        if self._years.get_by_id(payload.school_year_id) is None:
            raise NotFoundError(
                "Không tìm thấy năm học đã chọn.",
                code="SCHOOL_YEAR_NOT_FOUND",
            )
        classroom = self._classrooms.get_for_update(classroom_id)
        if classroom is None:
            raise NotFoundError(
                "Không tìm thấy lớp học.",
                code="CLASSROOM_NOT_FOUND",
            )
        if (classroom.school_year_id, classroom.level) != (
            payload.school_year_id,
            payload.level,
        ):
            raise BadRequestError(
                "Chỉ được đổi tên lớp; hãy tạo lớp mới khi thay đổi khối hoặc năm học.",
                code="CLASSROOM_IMMUTABLE_SCOPE",
            )
        duplicate = self._classrooms.get_by_year_and_name(
            payload.school_year_id, payload.name
        )
        if duplicate is not None and duplicate.id != classroom.id:
            raise ConflictError(
                "Tên lớp đã tồn tại trong năm học này.",
                code="CLASSROOM_ALREADY_EXISTS",
            )

        before = ClassroomResponse.model_validate(classroom).model_dump()
        classroom.name = payload.name
        self._db.flush()
        after = ClassroomResponse.model_validate(classroom).model_dump()
        self._audit.record(
            self._actor.id,
            "save_class",
            {"classroom_id": classroom.id, "before": before, "after": after},
        )
        self._db.commit()
        return ClassroomResponse.model_validate(classroom)

    def delete(self, classroom_id: int) -> MessageResponse:
        """Khóa lớp và chỉ cho phép xóa khi chưa có học sinh hay phân công giảng dạy."""
        ensure_manager(self._actor)
        classroom = self._classrooms.get_for_update(classroom_id)
        if classroom is None:
            raise NotFoundError(
                "Không tìm thấy lớp học.",
                code="CLASSROOM_NOT_FOUND",
            )
        if self._enrollments.exists_in_classroom(
            classroom.id
        ) or self._assignments.exists_for_classroom(classroom.id):
            raise ConflictError(
                "Lớp đã có học sinh hoặc phân công giảng dạy, không thể xóa.",
                code="CLASS_IN_USE",
            )
        snapshot = ClassroomResponse.model_validate(classroom).model_dump()
        self._classrooms.delete(classroom)
        self._audit.record(
            self._actor.id,
            "delete_class",
            {"classroom_id": classroom_id, "before": snapshot},
        )
        self._db.commit()
        return MessageResponse(message="Đã xóa lớp rỗng.")
