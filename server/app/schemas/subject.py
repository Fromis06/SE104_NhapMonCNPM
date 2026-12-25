"""Pydantic schema cho quản lý danh mục môn học theo QĐ4/QĐ6."""

from pydantic import Field

from app.schemas.common import InputBase, ResponseBase


class SubjectCreate(InputBase):
    """Dữ liệu tạo môn học mới trong danh mục."""

    name: str = Field(min_length=1, max_length=80)
    is_active: bool = True


class SubjectUpdate(InputBase):
    """Dữ liệu đổi tên hoặc bật/tắt trạng thái sử dụng của môn học."""

    name: str = Field(min_length=1, max_length=80)
    is_active: bool = True


class SubjectResponse(ResponseBase):
    """Thông tin môn học trả về sau khi tạo hoặc cập nhật."""

    id: int
    name: str
    is_active: bool
