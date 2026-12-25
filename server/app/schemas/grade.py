"""Pydantic schema cho nghiệp vụ nhận bảng điểm môn học (UC04)."""

from decimal import Decimal

from pydantic import Field

from app.schemas.common import InputBase, ResponseBase


class GradeUpdate(InputBase):
    """Dữ liệu lưu điểm 15 phút và 1 tiết (None thể hiện chưa nhập, khác 0)."""

    enrollment_id: int = Field(ge=1)
    subject_id: int = Field(ge=1)
    semester: int = Field(ge=1, le=2)
    short_score: Decimal | None = Field(
        default=None,
        ge=Decimal("0"),
        le=Decimal("10"),
        decimal_places=2,
        allow_inf_nan=False,
    )
    long_score: Decimal | None = Field(
        default=None,
        ge=Decimal("0"),
        le=Decimal("10"),
        decimal_places=2,
        allow_inf_nan=False,
    )


class GradebookRowResponse(ResponseBase):
    """Một dòng học sinh trên bảng điểm môn BM4."""

    code: str
    name: str
    enrollment_id: int
    short_score: Decimal | None
    long_score: Decimal | None
    average: Decimal | None


class GradeUpdateResponse(ResponseBase):
    """Phản hồi sau khi lưu điểm kèm điểm trung bình mới tính toán."""

    id: int
    short_score: Decimal | None
    long_score: Decimal | None
    average: Decimal | None
