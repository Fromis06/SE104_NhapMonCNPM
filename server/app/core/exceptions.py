"""Hệ thống ngoại lệ miền nghiệp vụ chuẩn hóa cho tầng Service."""

from typing import Any


class AppError(Exception):
    """Ngoại lệ nền dùng chung để tầng HTTP ánh xạ sang ErrorResponse thống nhất."""

    status_code: int = 400
    default_code: str = "APPLICATION_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        status_code: int | None = None,
        details: Any = None,
    ) -> None:
        """Khởi tạo ngoại lệ nghiệp vụ kèm mã lỗi máy đọc và thông báo tiếng Việt."""
        super().__init__(message)
        self.message = message
        self.code = code or self.default_code
        if status_code is not None:
            self.status_code = status_code
        self.details = details


class BadRequestError(AppError):
    """Vi phạm quy tắc nghiệp vụ hoặc điều kiện miền hợp lệ (400)."""

    status_code = 400
    default_code = "BAD_REQUEST"


class UnauthorizedError(AppError):
    """Chưa xác thực, phiên hết hạn hoặc tài khoản không hợp lệ (401)."""

    status_code = 401
    default_code = "UNAUTHORIZED"


class ForbiddenError(AppError):
    """Không đủ quyền vai trò, ngoài phạm vi phân công hoặc lỗi CSRF (403)."""

    status_code = 403
    default_code = "FORBIDDEN"


class NotFoundError(AppError):
    """Không tìm thấy bản ghi tài nguyên theo định danh yêu cầu (404)."""

    status_code = 404
    default_code = "NOT_FOUND"


class ConflictError(AppError):
    """Xung đột dữ liệu, trùng khóa, vượt sĩ số hoặc lệch version (409)."""

    status_code = 409
    default_code = "CONFLICT"
