"""Các Pydantic schema nền dùng chung toàn hệ thống."""

from typing import Any

from pydantic import BaseModel, ConfigDict


class InputBase(BaseModel):
    """Schema nền cho toàn bộ request body; chặn trường thừa và chuẩn hóa chuỗi."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ResponseBase(BaseModel):
    """Schema nền cho response ánh xạ từ ORM model."""

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    """Phản hồi chứa thông báo xác nhận thao tác thành công."""

    message: str


class ErrorDetail(BaseModel):
    """Chi tiết lỗi chuẩn trả về trong phong bì ErrorResponse."""

    code: str
    message: str
    details: Any = None


class ErrorResponse(BaseModel):
    """Cấu trúc lỗi JSON thống nhất cho toàn bộ 5 nguồn lỗi API."""

    error: ErrorDetail


class PaginatedResponse[T](BaseModel):
    """Schema phân trang chuẩn theo mô hình offset-based."""

    items: list[T]
    total: int
    page: int
    page_size: int


class HealthResponse(BaseModel):
    """Phản hồi kiểm tra sức khỏe hệ thống tại endpoint /health."""

    status: str
    database: str
