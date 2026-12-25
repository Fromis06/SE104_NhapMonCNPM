"""Dịch vụ tổng hợp danh mục năm học, lớp học, môn học và phân công."""

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.classroom_repository import ClassroomRepository
from app.repositories.school_year_repository import SchoolYearRepository
from app.repositories.subject_repository import SubjectRepository
from app.repositories.teaching_assignment_repository import (
    TeachingAssignmentRepository,
)
from app.schemas.catalog import (
    AssignmentItemResponse,
    CatalogResponse,
    ClassroomItemResponse,
    SchoolYearItemResponse,
    SubjectItemResponse,
)


class CatalogService:
    """Cung cấp danh mục điều khiển giao diện lọc theo vai trò người dùng."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo CatalogService với Session và tài khoản hiện hành."""
        self._actor = actor
        self._years = SchoolYearRepository(db)
        self._classrooms = ClassroomRepository(db)
        self._subjects = SubjectRepository(db)
        self._assignments = TeachingAssignmentRepository(db)

    def get_catalog(self) -> CatalogResponse:
        """Trả danh mục năm học, lớp học theo quyền, môn học và phân công."""
        assignments = self._assignments.list_by_user(self._actor.id)
        allowed_classroom_ids = (
            None
            if self._actor.role == "manager"
            else list({item.classroom_id for item in assignments})
        )
        classrooms = self._classrooms.list_all(classroom_ids=allowed_classroom_ids)
        return CatalogResponse(
            school_years=[
                SchoolYearItemResponse.model_validate(year)
                for year in self._years.list_all()
            ],
            classrooms=[
                ClassroomItemResponse.model_validate(classroom)
                for classroom in classrooms
            ],
            subjects=[
                SubjectItemResponse.model_validate(subject)
                for subject in self._subjects.list_all()
            ],
            assignments=[
                AssignmentItemResponse.model_validate(assignment)
                for assignment in assignments
            ],
        )
