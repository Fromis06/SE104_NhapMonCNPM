"""Nhóm endpoint quản lý danh mục môn học theo QĐ4 và QĐ6 (UC06)."""

from fastapi import APIRouter, Path, status

from app.api.deps import DbSession, ManagerUser
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.services.subject_service import SubjectService

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.post(
    "",
    response_model=SubjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_subject(
    payload: SubjectCreate,
    db: DbSession,
    actor: ManagerUser,
) -> SubjectResponse:
    """Thêm môn học mới vào danh mục."""
    return SubjectService(db, actor).create(payload)


@router.put(
    "/{subject_id}",
    response_model=SubjectResponse,
    status_code=status.HTTP_200_OK,
)
def update_subject(
    payload: SubjectUpdate,
    db: DbSession,
    actor: ManagerUser,
    subject_id: int = Path(..., ge=1),
) -> SubjectResponse:
    """Đổi tên hoặc ngừng/mở lại môn học mà vẫn bảo toàn điểm cũ."""
    return SubjectService(db, actor).update(subject_id, payload)
