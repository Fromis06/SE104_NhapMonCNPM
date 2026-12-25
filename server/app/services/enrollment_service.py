"""Dịch vụ nghiệp vụ lập danh sách lớp và chuyển lớp (UC02)."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.enrollment import Enrollment
from app.models.user import User
from app.repositories.classroom_repository import ClassroomRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.grade_repository import GradeRepository
from app.repositories.rule_repository import RuleRepository
from app.repositories.student_repository import StudentRepository
from app.schemas.enrollment import EnrollmentCreate, EnrollmentResponse
from app.services.audit_service import AuditService
from app.services.authz import ensure_manager


class EnrollmentService:
    """Điều phối xếp lớp/chuyển lớp với khóa giao dịch chống vượt sĩ số đồng thời."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo EnrollmentService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._rules = RuleRepository(db)
        self._classrooms = ClassroomRepository(db)
        self._students = StudentRepository(db)
        self._enrollments = EnrollmentRepository(db)
        self._grades = GradeRepository(db)
        self._audit = AuditService(db)

    def place(self, payload: EnrollmentCreate) -> EnrollmentResponse:
        """Khóa theo thứ tự rules -> classrooms -> enrollments để xếp/chuyển lớp."""
        ensure_manager(self._actor)

        # Thứ tự khóa cố định chống deadlock: rules -> classrooms -> enrollments
        rule = self._rules.get_for_update()
        if rule is None:
            raise NotFoundError(
                "Chưa khởi tạo cấu hình quy định hệ thống.",
                code="RULE_NOT_FOUND",
            )
        classroom = self._classrooms.get_for_update(payload.classroom_id)
        if classroom is None:
            raise NotFoundError(
                "Không tìm thấy lớp học đích.",
                code="CLASSROOM_NOT_FOUND",
            )
        student = self._students.get_by_id(payload.student_id)
        if student is None:
            raise NotFoundError(
                "Không tìm thấy hồ sơ học sinh.",
                code="STUDENT_NOT_FOUND",
            )
        enrollment = self._enrollments.get_by_student_and_year_for_update(
            payload.student_id, classroom.school_year_id
        )
        if enrollment is not None and enrollment.classroom_id == classroom.id:
            raise ConflictError(
                "Học sinh đã có trong lớp học này.",
                code="STUDENT_ALREADY_IN_CLASS",
            )

        current_size = self._enrollments.count_in_classroom(classroom.id)
        if current_size >= rule.max_size:
            raise ConflictError(
                "Lớp đã đạt sĩ số tối đa theo quy định.",
                code="CLASS_CAPACITY_EXCEEDED",
            )

        before_classroom_id: int | None = None
        if enrollment is not None:
            if self._grades.exists_for_enrollment(enrollment.id):
                raise ConflictError(
                    "Học sinh đã có dữ liệu điểm; không thể chuyển lớp trực tiếp.",
                    code="STUDENT_HAS_GRADES",
                )
            before_classroom_id = enrollment.classroom_id
            enrollment.classroom_id = classroom.id
            self._db.flush()
        else:
            enrollment = Enrollment(
                student_id=student.id,
                school_year_id=classroom.school_year_id,
                classroom_id=classroom.id,
            )
            self._enrollments.add(enrollment)

        self._audit.record(
            self._actor.id,
            "place_student",
            {
                "enrollment_id": enrollment.id,
                "student_id": student.id,
                "school_year_id": classroom.school_year_id,
                "before": {"classroom_id": before_classroom_id},
                "after": {"classroom_id": classroom.id},
            },
        )
        self._db.commit()
        return EnrollmentResponse(
            id=enrollment.id,
            student_id=enrollment.student_id,
            school_year_id=enrollment.school_year_id,
            classroom_id=enrollment.classroom_id,
            message="Đã cập nhật danh sách lớp.",
        )
