"""Nhóm endpoint đọc và lưu bảng điểm môn học BM4 (UC04)."""

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.grade import (
    GradebookRowResponse,
    GradeUpdate,
    GradeUpdateResponse,
)
from app.services.grade_service import GradeService

router = APIRouter(prefix="/grades", tags=["Grades"])


@router.get(
    "",
    response_model=list[GradebookRowResponse],
    status_code=status.HTTP_200_OK,
)
def get_gradebook(
    db: DbSession,
    actor: CurrentUser,
    classroom_id: int = Query(..., ge=1),
    subject_id: int = Query(..., ge=1),
    semester: int = Query(default=1, ge=1, le=2),
) -> list[GradebookRowResponse]:
    """Lấy bảng điểm môn BM4 theo lớp, môn học và học kỳ."""
    return GradeService(db, actor).get_gradebook(classroom_id, subject_id, semester)


@router.put(
    "",
    response_model=GradeUpdateResponse,
    status_code=status.HTTP_200_OK,
)
def save_grade(
    payload: GradeUpdate,
    db: DbSession,
    actor: CurrentUser,
) -> GradeUpdateResponse:
    """Lưu điểm 15 phút và 1 tiết cho học sinh theo phân công giảng dạy."""
    return GradeService(db, actor).save_grade(payload)
