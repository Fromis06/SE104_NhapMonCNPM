"""Pydantic schema cho nghiệp vụ báo cáo tổng kết môn và học kỳ (UC05)."""

from decimal import Decimal

from app.schemas.common import ResponseBase


class ReportRowResponse(ResponseBase):
    """Một dòng thống kê theo lớp trong báo cáo BM5.1 / BM5.2."""

    classroom_id: int
    classroom_name: str
    size: int
    complete: int
    missing: int
    passed: int
    rate: Decimal | None


class ReportResponse(ResponseBase):
    """Kết quả báo cáo tổng kết kèm thông tin phiên bản và ngưỡng điểm đạt."""

    rule_version: int
    pass_score: Decimal
    items: list[ReportRowResponse]
