"""Pydantic schema cho quản lý danh mục lớp học theo QĐ6."""

from pydantic import Field

from app.schemas.common import InputBase, ResponseBase


class ClassroomCreate(InputBase):
    """Dữ liệu tạo lớp học mới thuộc một năm học và khối lớp (10, 11, 12)."""

    school_year_id: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=20)
    level: int = Field(ge=10, le=12)


class ClassroomUpdate(InputBase):
    """Dữ liệu cập nhật tên lớp học (không cho phép đổi khối hoặc năm học)."""

    school_year_id: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=20)
    level: int = Field(ge=10, le=12)


class ClassroomResponse(ResponseBase):
    """Thông tin lớp học trả về sau khi tạo hoặc cập nhật."""

    id: int
    school_year_id: int
    name: str
    level: int
