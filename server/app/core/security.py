"""Tiện ích bảo mật tập trung: băm mật khẩu bcrypt, JWT Access/Refresh và CSRF."""

import secrets
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Literal

import bcrypt
import jwt

from app.core.config import Settings
from app.core.exceptions import UnauthorizedError

ACCESS_COOKIE_NAME = "school_access_token"
REFRESH_COOKIE_NAME = "school_refresh_token"
MIN_PASSWORD_BYTES = 8
MAX_PASSWORD_BYTES = 72


@dataclass(frozen=True, slots=True)
class TokenPayload:
    """Thông tin trích xuất an toàn sau khi giải mã JWT."""

    user_id: int
    token_type: Literal["access", "refresh"]
    jti: str
    csrf: str | None = None


def hash_password(password: str) -> str:
    """Băm mật khẩu bằng bcrypt sau khi kiểm tra giới hạn 8–72 byte UTF-8."""
    raw = password.encode("utf-8")
    if not MIN_PASSWORD_BYTES <= len(raw) <= MAX_PASSWORD_BYTES:
        raise ValueError("Mật khẩu phải có độ dài từ 8 đến 72 byte UTF-8.")
    return bcrypt.hashpw(raw, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Đối chiếu mật khẩu đầu vào với chuỗi băm bcrypt an toàn độ dài."""
    raw = password.encode("utf-8")
    if not 1 <= len(raw) <= MAX_PASSWORD_BYTES:
        return False
    return bcrypt.checkpw(raw, password_hash.encode("utf-8"))


def generate_csrf_token() -> str:
    """Sinh mã CSRF ngẫu nhiên an toàn bằng thư viện secrets."""
    return secrets.token_urlsafe(24)


def verify_csrf_token(provided: str, expected: str) -> bool:
    """So sánh mã CSRF theo thời gian hằng để tránh timing attack."""
    if not provided or not expected:
        return False
    return secrets.compare_digest(provided, expected)


def create_access_token(user_id: int, csrf_token: str, settings: Settings) -> str:
    """Tạo JWT Access Token ngắn hạn kèm claim csrf và jti."""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
        "type": "access",
        "csrf": csrf_token,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: int, settings: Settings) -> str:
    """Tạo JWT Refresh Token dài hạn phục vụ cơ chế xoay vòng phiên."""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(days=settings.refresh_token_expire_days),
        "type": "refresh",
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(
    token: str,
    expected_type: Literal["access", "refresh"],
    settings: Settings,
) -> TokenPayload:
    """Giải mã và xác thực JWT theo đúng thuật toán cấu hình và loại token."""
    if not token:
        raise UnauthorizedError("Phiên đăng nhập không hợp lệ hoặc đã hết hạn.")
    try:
        raw = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp", "iat", "type", "jti"]},
        )
        token_type = raw.get("type")
        if token_type != expected_type:
            raise UnauthorizedError("Loại token xác thực không hợp lệ.")
        user_id = int(raw["sub"])
        jti = str(raw["jti"])
        csrf = raw.get("csrf")
        if expected_type == "access" and (not isinstance(csrf, str) or not csrf):
            raise UnauthorizedError("Token phiên thiếu mã bảo vệ CSRF.")
    except UnauthorizedError:
        raise
    except (jwt.PyJWTError, ValueError, KeyError, TypeError):
        raise UnauthorizedError(
            "Phiên đăng nhập không hợp lệ hoặc đã hết hạn."
        ) from None
    return TokenPayload(
        user_id=user_id,
        token_type=expected_type,
        jti=jti,
        csrf=csrf if isinstance(csrf, str) else None,
    )
