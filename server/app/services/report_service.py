"""Dịch vụ tổng hợp báo cáo tổng kết môn (BM5.1) và học kỳ (BM5.2) (UC05)."""

from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, NotFoundError
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.user import User
from app.repositories.classroom_repository import ClassroomRepository
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.grade_repository import GradeRepository
from app.repositories.rule_repository import RuleRepository
from app.repositories.school_year_repository import SchoolYearRepository
from app.repositories.subject_repository import SubjectRepository
from app.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.schemas.report import ReportResponse, ReportRowResponse
from app.services.authz import compute_semester_average


class ReportService:
    """Tổng hợp báo cáo tổng kết theo lô không phát sinh N+1 query."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo ReportService gắn với Session và tài khoản hiện hành."""
        self._actor = actor
        self._rules = RuleRepository(db)
        self._years = SchoolYearRepository(db)
        self._classrooms = ClassroomRepository(db)
        self._enrollments = EnrollmentRepository(db)
        self._grades = GradeRepository(db)
        self._subjects = SubjectRepository(db)
        self._assignments = TeachingAssignmentRepository(db)

    def build_report(
        self,
        *,
        school_year_id: int,
        semester: int,
        subject_id: int | None,
    ) -> ReportResponse:
        """Lập báo cáo BM5.1 (có subject_id) hoặc BM5.2 (không có subject_id)."""
        if self._years.get_by_id(school_year_id) is None:
            raise NotFoundError(
                "Không tìm thấy năm học đã chọn.",
                code="SCHOOL_YEAR_NOT_FOUND",
            )
        if subject_id is not None and self._subjects.get_by_id(subject_id) is None:
            raise NotFoundError(
                "Không tìm thấy môn học đã chọn.",
                code="SUBJECT_NOT_FOUND",
            )
        rule = self._rules.get_current()
        if rule is None:
            raise NotFoundError(
                "Chưa khởi tạo cấu hình quy định hệ thống.",
                code="RULE_NOT_FOUND",
            )

        allowed_classroom_ids: list[int] | None = None
        if self._actor.role != "manager":
            assignments = self._assignments.list_by_user(self._actor.id)
            if subject_id is not None:
                allowed_classroom_ids = list(
                    {
                        item.classroom_id
                        for item in assignments
                        if item.subject_id == subject_id
                    }
                )
                if not allowed_classroom_ids:
                    raise ForbiddenError(
                        "Giáo viên không được phân công giảng dạy môn học này.",
                        code="SUBJECT_ACCESS_DENIED",
                    )
            else:
                allowed_classroom_ids = list(
                    {item.classroom_id for item in assignments}
                )

        classrooms = self._classrooms.list_all(
            school_year_id=school_year_id,
            classroom_ids=allowed_classroom_ids,
        )
        classroom_ids = [classroom.id for classroom in classrooms]
        enrollments = self._enrollments.list_by_classroom_ids(classroom_ids)
        enrollments_by_class: dict[int, list[Enrollment]] = defaultdict(list)
        for enrollment in enrollments:
            enrollments_by_class[enrollment.classroom_id].append(enrollment)

        enrollment_ids = [enrollment.id for enrollment in enrollments]
        grades = self._grades.list_by_enrollment_ids(
            enrollment_ids,
            semester=semester,
            subject_id=subject_id,
        )
        grades_by_enrollment: dict[int, list[Grade]] = defaultdict(list)
        for grade in grades:
            grades_by_enrollment[grade.enrollment_id].append(grade)

        active_subject_ids = (
            self._subjects.list_active_ids() if subject_id is None else set()
        )

        rows: list[ReportRowResponse] = []
        for classroom in classrooms:
            class_enrollments = enrollments_by_class[classroom.id]
            values: list[Decimal | None] = []
            for enrollment in class_enrollments:
                enr_grades = grades_by_enrollment[enrollment.id]
                if subject_id is None:
                    val = compute_semester_average(enr_grades, active_subject_ids)
                else:
                    val = enr_grades[0].average if enr_grades else None
                values.append(val)

            size = len(values)
            complete = sum(val is not None for val in values)
            passed = sum(val is not None and val >= rule.pass_score for val in values)
            rate: Decimal | None = None
            if size > 0 and complete == size:
                rate = (Decimal(passed * 100) / Decimal(size)).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            rows.append(
                ReportRowResponse(
                    classroom_id=classroom.id,
                    classroom_name=classroom.name,
                    size=size,
                    complete=complete,
                    missing=size - complete,
                    passed=passed,
                    rate=rate,
                )
            )

        return ReportResponse(
            rule_version=rule.version,
            pass_score=rule.pass_score,
            items=rows,
        )
