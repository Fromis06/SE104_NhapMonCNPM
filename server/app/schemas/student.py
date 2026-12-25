"""Pydantic schema cho nghiệp vụ tiếp nhận (UC01) và tra cứu học sinh (UC03)."""

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import Field, field_validator

from app.schemas.common import InputBase, ResponseBase


class StudentCreate(InputBase):
    """Hồ sơ tiếp nhận học sinh mới theo BM1 và năm học đối chiếu QĐ1."""

    code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=2, max_length=120)
    gender: Literal["Nam", "Nữ", "Khác"]
    birth_date: date
    address: str = Field(min_length=1, max_length=300)
    email: str = Field(min_length=3, max_length=150)
    school_year_id: int = Field(ge=1)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        """Kiểm tra định dạng email hợp lệ có phần tên và tên miền."""
        if "@" not in value or " " in value:
            raise ValueError("Địa chỉ email không hợp lệ.")
        local, _, domain = value.partition("@")
        if (
            not local
            or "." not in domain
            or domain.startswith(".")
            or domain.endswith(".")
        ):
            raise ValueError("Địa chỉ email không hợp lệ.")
        return value


class StudentCreateResponse(ResponseBase):
    """Phản hồi sau khi tiếp nhận hồ sơ học sinh thành công."""

    id: int
    code: str
    name: str


class StudentListItemResponse(ResponseBase):
    """Một dòng kết quả tra cứu học sinh BM3 / danh sách lớp BM2."""

    id: int
    code: str
    name: str
    gender: str
    birth_date: date
    address: str
    email: str
    classroom_id: int | None
    classroom_name: str | None
    enrollment_id: int | None
    semester_1: Decimal | None
    semester_2: Decimal | None
