"""Endpoint xếp lớp và chuyển lớp cho học sinh (UC02)."""

from fastapi import APIRouter, status

from app.api.deps import DbSession, ManagerUser
from app.schemas.enrollment import EnrollmentCreate, EnrollmentResponse
from app.services.enrollment_service import EnrollmentService

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


@router.post(
    "",
    response_model=EnrollmentResponse,
    status_code=status.HTTP_200_OK,
)
def place_student(
    payload: EnrollmentCreate,
    db: DbSession,
    actor: ManagerUser,
) -> EnrollmentResponse:
    """Xếp lớp mới hoặc chuyển lớp (khi học sinh chưa có điểm) theo QĐ2."""
    return EnrollmentService(db, actor).place(payload)
