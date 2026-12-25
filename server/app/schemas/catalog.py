"""Pydantic schema cho danh mục dùng chung trên giao diện (/api/v1/catalog)."""

from datetime import date

from app.schemas.common import ResponseBase


class SchoolYearItemResponse(ResponseBase):
    """Một mục năm học trong danh mục."""

    id: int
    name: str
    admission_date: date


class ClassroomItemResponse(ResponseBase):
    """Một mục lớp học thuộc năm học trong danh mục."""

    id: int
    school_year_id: int
    name: str
    level: int


class SubjectItemResponse(ResponseBase):
    """Một mục môn học kèm trạng thái hoạt động trong danh mục."""

    id: int
    name: str
    is_active: bool


class AssignmentItemResponse(ResponseBase):
    """Một cặp lớp và môn được phân công cho tài khoản giáo viên hiện tại."""

    classroom_id: int
    subject_id: int


class CatalogResponse(ResponseBase):
    """Tổng hợp danh mục năm học, lớp học, môn học và phân công giảng dạy."""

    school_years: list[SchoolYearItemResponse]
    classrooms: list[ClassroomItemResponse]
    subjects: list[SubjectItemResponse]
    assignments: list[AssignmentItemResponse]
