"""Dịch vụ nghiệp vụ tiếp nhận học sinh (UC01) và tra cứu học sinh (UC03)."""

from collections import defaultdict
from datetime import date

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models.grade import Grade
from app.models.student import Student
from app.models.user import User
from app.repositories.grade_repository import GradeRepository
from app.repositories.rule_repository import RuleRepository
from app.repositories.school_year_repository import SchoolYearRepository
from app.repositories.student_repository import StudentRepository
from app.repositories.subject_repository import SubjectRepository
from app.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.schemas.common import PaginatedResponse
from app.schemas.student import (
    StudentCreate,
    StudentCreateResponse,
    StudentListItemResponse,
)
from app.services.audit_service import AuditService
from app.services.authz import (
    compute_semester_average,
    ensure_classroom_access,
    ensure_manager,
)


def age_on(birthday: date, reference: date) -> int:
    """Tính tuổi tròn của học sinh tại ngày mốc tiếp nhận của năm học."""
    return (
        reference.year
        - birthday.year
        - ((reference.month, reference.day) < (birthday.month, birthday.day))
    )


class StudentService:
    """Điều phối tiếp nhận hồ sơ BM1/QĐ1 và tra cứu phân trang BM3."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo StudentService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._students = StudentRepository(db)
        self._years = SchoolYearRepository(db)
        self._rules = RuleRepository(db)
        self._grades = GradeRepository(db)
        self._subjects = SubjectRepository(db)
        self._assignments = TeachingAssignmentRepository(db)
        self._audit = AuditService(db)

    def admit(self, payload: StudentCreate) -> StudentCreateResponse:
        """Kiểm tra tuổi theo QĐ1, chống trùng mã, lưu hồ sơ và audit log."""
        ensure_manager(self._actor)
        school_year = self._years.get_by_id(payload.school_year_id)
        if school_year is None:
            raise NotFoundError(
                "Không tìm thấy năm học đã chọn.",
                code="SCHOOL_YEAR_NOT_FOUND",
            )
        rule = self._rules.get_for_update()
        if rule is None:
            raise NotFoundError(
                "Chưa khởi tạo cấu hình quy định hệ thống.",
                code="RULE_NOT_FOUND",
            )
        student_age = age_on(payload.birth_date, school_year.admission_date)
        if not rule.min_age <= student_age <= rule.max_age:
            raise BadRequestError(
                f"Tuổi tiếp nhận phải từ {rule.min_age} đến {rule.max_age}.",
                code="STUDENT_AGE_OUT_OF_RANGE",
            )
        if self._students.get_by_code(payload.code) is not None:
            raise ConflictError(
                "Mã học sinh đã tồn tại trong hệ thống.",
                code="STUDENT_CODE_EXISTS",
            )
        student = Student(
            code=payload.code,
            name=payload.name,
            gender=payload.gender,
            birth_date=payload.birth_date,
            address=payload.address,
            email=payload.email,
        )
        self._students.add(student)
        self._audit.record(
            self._actor.id,
            "admit_student",
            {
                "student_id": student.id,
                "code": student.code,
                "school_year_id": school_year.id,
                "rule_version": rule.version,
            },
        )
        self._db.commit()
        return StudentCreateResponse.model_validate(student)

    def search(
        self,
        *,
        school_year_id: int,
        classroom_id: int | None,
        search: str,
        page: int,
        page_size: int,
    ) -> PaginatedResponse[StudentListItemResponse]:
        """Tra cứu học sinh BM3/BM2 kèm điểm TB HK I & II không phát sinh N+1 query."""
        if self._years.get_by_id(school_year_id) is None:
            raise NotFoundError(
                "Không tìm thấy năm học đã chọn.",
                code="SCHOOL_YEAR_NOT_FOUND",
            )
        if classroom_id is not None:
            ensure_classroom_access(self._db, self._actor, classroom_id)
        allowed_classroom_ids = (
            None
            if self._actor.role == "manager"
            else self._assignments.list_classroom_ids_by_user(self._actor.id)
        )
        total, rows = self._students.search_paginated(
            school_year_id=school_year_id,
            classroom_id=classroom_id,
            allowed_classroom_ids=allowed_classroom_ids,
            search=search.strip(),
            page=page,
            page_size=page_size,
        )
        enrollment_ids = [
            enrollment.id for _, enrollment, _ in rows if enrollment is not None
        ]
        grades_by_key: dict[tuple[int, int], list[Grade]] = defaultdict(list)
        active_subject_ids: set[int] = set()
        if enrollment_ids:
            active_subject_ids = self._subjects.list_active_ids()
            for grade in self._grades.list_by_enrollment_ids(enrollment_ids):
                grades_by_key[(grade.enrollment_id, grade.semester)].append(grade)

        items: list[StudentListItemResponse] = []
        for student, enrollment, classroom in rows:
            sem1 = (
                compute_semester_average(
                    grades_by_key[(enrollment.id, 1)], active_subject_ids
                )
                if enrollment is not None
                else None
            )
            sem2 = (
                compute_semester_average(
                    grades_by_key[(enrollment.id, 2)], active_subject_ids
                )
                if enrollment is not None
                else None
            )
            items.append(
                StudentListItemResponse(
                    id=student.id,
                    code=student.code,
                    name=student.name,
                    gender=student.gender,
                    birth_date=student.birth_date,
                    address=student.address,
                    email=student.email,
                    classroom_id=classroom.id if classroom is not None else None,
                    classroom_name=classroom.name if classroom is not None else None,
                    enrollment_id=enrollment.id if enrollment is not None else None,
                    semester_1=sem1,
                    semester_2=sem2,
                )
            )
        return PaginatedResponse[StudentListItemResponse](
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )
