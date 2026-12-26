"""Endpoint lập báo cáo tổng kết môn BM5.1 và học kỳ BM5.2 (UC05)."""

from fastapi import APIRouter, Query, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.report import ReportResponse
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get(
    "",
    response_model=ReportResponse,
    status_code=status.HTTP_200_OK,
)
def get_report(
    db: DbSession,
    actor: CurrentUser,
    school_year_id: int = Query(..., ge=1),
    semester: int = Query(default=1, ge=1, le=2),
    subject_id: int | None = Query(default=None, ge=1),
) -> ReportResponse:
    """Tổng hợp báo cáo BM5.1 (khi chọn môn) hoặc BM5.2 (tổng kết học kỳ)."""
    return ReportService(db, actor).build_report(
        school_year_id=school_year_id,
        semester=semester,
        subject_id=subject_id,
    )
