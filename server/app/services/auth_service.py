"""Dịch vụ xác thực, tạo phiên JWT và xoay vòng Refresh Token (SD-00)."""

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_csrf_token,
    verify_csrf_token,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthUserResponse, LoginRequest

SAFE_HTTP_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


@dataclass(frozen=True, slots=True)
class AuthContext:
    """Ngữ cảnh phiên đã xác thực gồm đối tượng User và mã CSRF gắn với Access Token."""

    user: User
    csrf_token: str


@dataclass(frozen=True, slots=True)
class AuthSessionResult:
    """Kết quả xác thực trả cho tầng route để đặt cookie HttpOnly."""

    user: AuthUserResponse
    access_token: str
    refresh_token: str


class AuthService:
    """Điều phối nghiệp vụ đăng nhập, xác thực phiên, xoay vòng token và hồ sơ."""

    def __init__(self, db: Session, settings: Settings | None = None) -> None:
        """Khởi tạo AuthService với Session hiện tại và cấu hình bảo mật."""
        self._users = UserRepository(db)
        self._settings = settings or get_settings()

    def _issue_session(self, user: User) -> AuthSessionResult:
        """Phát hành cặp Access Token + Refresh Token mới kèm mã CSRF."""
        csrf_token = generate_csrf_token()
        access_token = create_access_token(user.id, csrf_token, self._settings)
        refresh_token = create_refresh_token(user.id, self._settings)
        profile = AuthUserResponse(
            id=user.id,
            username=user.username,
            name=user.name,
            role=user.role,
            csrf_token=csrf_token,
        )
        return AuthSessionResult(
            user=profile,
            access_token=access_token,
            refresh_token=refresh_token,
        )

    def authenticate_access(
        self,
        access_token: str,
        *,
        method: str,
        provided_csrf: str,
    ) -> AuthContext:
        """Xác thực Access Token, trạng thái tài khoản và bảo vệ CSRF khi ghi."""
        token_payload = decode_token(access_token, "access", self._settings)
        user = self._users.get_by_id(token_payload.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError(
                "Tài khoản không còn hiệu lực.",
                code="ACCOUNT_INACTIVE",
            )
        expected_csrf = token_payload.csrf or ""
        if method.upper() not in SAFE_HTTP_METHODS and not verify_csrf_token(
            provided_csrf, expected_csrf
        ):
            raise ForbiddenError(
                "Yêu cầu thiếu hoặc sai mã chống giả mạo CSRF.",
                code="CSRF_INVALID",
            )
        return AuthContext(user=user, csrf_token=expected_csrf)

    def login(self, payload: LoginRequest) -> AuthSessionResult:
        """Xác thực tài khoản bằng bcrypt và cấp phiên JWT mới."""
        user = self._users.get_by_username(payload.username)
        if (
            user is None
            or not user.is_active
            or not verify_password(payload.password, user.password_hash)
        ):
            raise UnauthorizedError(
                "Tên đăng nhập hoặc mật khẩu không đúng.",
                code="INVALID_CREDENTIALS",
            )
        return self._issue_session(user)

    def refresh(self, refresh_token: str) -> AuthSessionResult:
        """Kiểm tra Refresh Token, trạng thái tài khoản và xoay vòng cặp token mới."""
        token_payload = decode_token(refresh_token, "refresh", self._settings)
        user = self._users.get_by_id(token_payload.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError(
                "Tài khoản không còn hiệu lực.",
                code="ACCOUNT_INACTIVE",
            )
        return self._issue_session(user)

    @staticmethod
    def get_profile(actor: User, csrf_token: str) -> AuthUserResponse:
        """Chuyển đổi thông tin tài khoản hiện hành sang response an toàn."""
        return AuthUserResponse(
            id=actor.id,
            username=actor.username,
            name=actor.name,
            role=actor.role,
            csrf_token=csrf_token,
        )
