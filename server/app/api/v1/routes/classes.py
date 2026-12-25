"""Nhóm endpoint quản lý danh mục lớp học theo QĐ6 (UC06)."""

from fastapi import APIRouter, Path, status

from app.api.deps import DbSession, ManagerUser
from app.schemas.classroom import ClassroomCreate, ClassroomResponse, ClassroomUpdate
from app.schemas.common import MessageResponse
from app.services.classroom_service import ClassroomService

router = APIRouter(prefix="/classes", tags=["Classes"])


@router.post(
    "",
    response_model=ClassroomResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_classroom(
    payload: ClassroomCreate,
    db: DbSession,
    actor: ManagerUser,
) -> ClassroomResponse:
    """Thêm mới lớp học thuộc khối 10, 11 hoặc 12 trong năm học."""
    return ClassroomService(db, actor).create(payload)


@router.put(
    "/{classroom_id}",
    response_model=ClassroomResponse,
    status_code=status.HTTP_200_OK,
)
def update_classroom(
    payload: ClassroomUpdate,
    db: DbSession,
    actor: ManagerUser,
    classroom_id: int = Path(..., ge=1),
) -> ClassroomResponse:
    """Đổi tên lớp học hiện có theo QĐ6."""
    return ClassroomService(db, actor).update(classroom_id, payload)


@router.delete(
    "/{classroom_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
)
def delete_classroom(
    db: DbSession,
    actor: ManagerUser,
    classroom_id: int = Path(..., ge=1),
) -> MessageResponse:
    """Xóa lớp rỗng chưa có học sinh và chưa có phân công giảng dạy."""
    return ClassroomService(db, actor).delete(classroom_id)
