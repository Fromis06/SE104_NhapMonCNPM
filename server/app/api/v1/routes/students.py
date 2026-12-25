"""Nhóm endpoint tiếp nhận hồ sơ (UC01) và tra cứu học sinh (UC03)."""

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DbSession, ManagerUser
from app.schemas.common import PaginatedResponse
from app.schemas.student import (
    StudentCreate,
    StudentCreateResponse,
    StudentListItemResponse,
)
from app.services.student_service import StudentService

router = APIRouter(prefix="/students", tags=["Students"])


@router.get(
    "",
    response_model=PaginatedResponse[StudentListItemResponse],
    status_code=status.HTTP_200_OK,
)
def list_students(
    db: DbSession,
    actor: CurrentUser,
    school_year_id: int = Query(..., ge=1),
    classroom_id: int | None = Query(default=None, ge=1),
    search: str = Query(default="", max_length=120),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedResponse[StudentListItemResponse]:
    """Tra cứu danh sách học sinh BM3/BM2 có lọc lớp, tìm kiếm và phân trang."""
    return StudentService(db, actor).search(
        school_year_id=school_year_id,
        classroom_id=classroom_id,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.post(
    "",
    response_model=StudentCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def admit_student(
    payload: StudentCreate,
    db: DbSession,
    actor: ManagerUser,
) -> StudentCreateResponse:
    """Tiếp nhận hồ sơ học sinh mới theo BM1 và quy định tuổi QĐ1."""
    return StudentService(db, actor).admit(payload)
