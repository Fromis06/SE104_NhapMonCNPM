"""Pydantic schema cho xác thực và quản lý phiên đăng nhập."""

from pydantic import Field, field_validator

from app.core.security import MAX_PASSWORD_BYTES
from app.schemas.common import InputBase, ResponseBase


class LoginRequest(InputBase):
    """Dữ liệu đầu vào khi người dùng đăng nhập hệ thống."""

    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_BYTES)

    @field_validator("password")
    @classmethod
    def validate_password_utf8_bytes(cls, value: str) -> str:
        """Từ chối mật khẩu vượt quá 72 byte UTF-8 (kể cả ký tự có dấu)."""
        if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError("Mật khẩu vượt quá giới hạn 72 byte UTF-8.")
        return value


class AuthUserResponse(ResponseBase):
    """Thông tin phiên người dùng trả về cho giao diện sau khi xác thực."""

    id: int
    username: str
    name: str
    role: str
    csrf_token: str
