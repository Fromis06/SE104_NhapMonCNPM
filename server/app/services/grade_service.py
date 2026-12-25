"""Dịch vụ nghiệp vụ nhận và cập nhật bảng điểm môn học (UC04)."""

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, NotFoundError
from app.models.grade import Grade
from app.models.user import User
from app.repositories.classroom_repository import ClassroomRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.grade_repository import GradeRepository
from app.repositories.subject_repository import SubjectRepository
from app.schemas.grade import (
    GradebookRowResponse,
    GradeUpdate,
    GradeUpdateResponse,
)
from app.services.audit_service import AuditService
from app.services.authz import ensure_classroom_access


class GradeService:
    """Điều phối đọc bảng điểm BM4 và cập nhật điểm theo phân công giảng dạy."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo GradeService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._classrooms = ClassroomRepository(db)
        self._enrollments = EnrollmentRepository(db)
        self._subjects = SubjectRepository(db)
        self._grades = GradeRepository(db)
        self._audit = AuditService(db)

    def get_gradebook(
        self, classroom_id: int, subject_id: int, semester: int
    ) -> list[GradebookRowResponse]:
        """Lấy bảng điểm môn BM4 theo lớp, môn và học kỳ bằng một truy vấn SQL."""
        ensure_classroom_access(self._db, self._actor, classroom_id, subject_id)
        if self._classrooms.get_by_id(classroom_id) is None:
            raise NotFoundError(
                "Không tìm thấy lớp học.",
                code="CLASSROOM_NOT_FOUND",
            )
        if self._subjects.get_by_id(subject_id) is None:
            raise NotFoundError(
                "Không tìm thấy môn học.",
                code="SUBJECT_NOT_FOUND",
            )
        rows = self._grades.list_gradebook(classroom_id, subject_id, semester)
        return [
            GradebookRowResponse(
                code=student.code,
                name=student.name,
                enrollment_id=enrollment.id,
                short_score=grade.short_score if grade is not None else None,
                long_score=grade.long_score if grade is not None else None,
                average=grade.average if grade is not None else None,
            )
            for student, enrollment, grade in rows
        ]

    def save_grade(self, payload: GradeUpdate) -> GradeUpdateResponse:
        """Khóa lượt học, kiểm tra quyền và môn hoạt động, lưu điểm và audit log."""
        enrollment = self._enrollments.get_for_update(payload.enrollment_id)
        if enrollment is None:
            raise NotFoundError(
                "Không tìm thấy lượt xếp lớp của học sinh.",
                code="ENROLLMENT_NOT_FOUND",
            )
        ensure_classroom_access(
            self._db, self._actor, enrollment.classroom_id, payload.subject_id
        )
        subject = self._subjects.get_by_id(payload.subject_id)
        if subject is None:
            raise NotFoundError(
                "Không tìm thấy môn học.",
                code="SUBJECT_NOT_FOUND",
            )
        if not subject.is_active:
            raise BadRequestError(
                "Môn học đã ngừng sử dụng, không thể nhập hoặc sửa điểm.",
                code="SUBJECT_INACTIVE",
            )

        grade = self._grades.get_by_key(enrollment.id, subject.id, payload.semester)
        if grade is None:
            grade = Grade(
                enrollment_id=enrollment.id,
                subject_id=subject.id,
                semester=payload.semester,
            )
            self._grades.add(grade)

        before = {
            "short_score": grade.short_score,
            "long_score": grade.long_score,
        }
        try:
            grade.replace_scores(payload.short_score, payload.long_score)
        except ValueError as exc:
            raise BadRequestError(str(exc), code="INVALID_SCORE") from exc
        self._db.flush()

        self._audit.record(
            self._actor.id,
            "save_grade",
            {
                "grade_id": grade.id,
                "enrollment_id": enrollment.id,
                "subject_id": subject.id,
                "semester": payload.semester,
                "before": before,
                "after": {
                    "short_score": grade.short_score,
                    "long_score": grade.long_score,
                },
            },
        )
        self._db.commit()
        return GradeUpdateResponse(
            id=grade.id,
            short_score=grade.short_score,
            long_score=grade.long_score,
            average=grade.average,
        )
