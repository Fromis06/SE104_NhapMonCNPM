"""Pydantic schema cho cấu hình quy định hiện hành (QĐ1–QĐ6)."""

from decimal import Decimal

from pydantic import Field, model_validator

from app.schemas.common import InputBase, ResponseBase


class RuleUpdate(InputBase):
    """Dữ liệu cập nhật quy định QĐ6 kèm version kiểm soát ghi đè đồng thời."""

    min_age: int = Field(ge=1, le=100)
    max_age: int = Field(ge=1, le=100)
    max_size: int = Field(ge=1, le=1000)
    pass_score: Decimal = Field(
        ge=Decimal("0"),
        le=Decimal("10"),
        decimal_places=2,
        allow_inf_nan=False,
    )
    version: int = Field(ge=1)

    @model_validator(mode="after")
    def validate_age_range(self) -> "RuleUpdate":
        """Từ chối khoảng tuổi có min_age lớn hơn max_age."""
        if self.min_age > self.max_age:
            raise ValueError("Tuổi tối thiểu không được lớn hơn tuổi tối đa.")
        return self


class RuleResponse(ResponseBase):
    """Cấu hình quy định đang áp dụng toàn hệ thống."""

    min_age: int
    max_age: int
    max_size: int
    pass_score: Decimal
    version: int
