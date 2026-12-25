"""Nhóm endpoint xác thực, quản lý phiên và làm mới Refresh Token (SD-00)."""

from fastapi import APIRouter, Request, Response, status

from app.api.deps import CurrentAuth, CurrentUser, DbSession
from app.core.config import get_settings
from app.core.security import ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME
from app.schemas.auth import AuthUserResponse, LoginRequest
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService, AuthSessionResult

router = APIRouter(prefix="/auth", tags=["Auth"])


def _set_auth_cookies(response: Response, result: AuthSessionResult) -> None:
    """Thiết lập cặp HttpOnly Cookie (Access + Refresh) theo chuẩn bảo mật."""
    settings = get_settings()
    response.set_cookie(
        key=ACCESS_COOKIE_NAME,
        value=result.access_token,
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
        path="/api",
        max_age=settings.access_token_expire_minutes * 60,
    )
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=result.refresh_token,
        httponly=True,
        samesite="strict",
        secure=settings.cookie_secure,
        path="/api/v1/auth",
        max_age=settings.refresh_token_expire_days * 86400,
    )


def _clear_auth_cookies(response: Response) -> None:
    """Xóa đồng thời cả Access Token và Refresh Token khỏi trình duyệt."""
    settings = get_settings()
    response.delete_cookie(
        key=ACCESS_COOKIE_NAME,
        path="/api",
        httponly=True,
        samesite="lax",
        secure=settings.cookie_secure,
    )
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path="/api/v1/auth",
        httponly=True,
        samesite="strict",
        secure=settings.cookie_secure,
    )


@router.post(
    "/login",
    response_model=AuthUserResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    payload: LoginRequest,
    response: Response,
    db: DbSession,
) -> AuthUserResponse:
    """Đăng nhập bằng tên tài khoản và mật khẩu, cấp cặp cookie HttpOnly."""
    result = AuthService(db).login(payload)
    _set_auth_cookies(response, result)
    return result.user


@router.post(
    "/refresh",
    response_model=AuthUserResponse,
    status_code=status.HTTP_200_OK,
)
def refresh_session(
    request: Request,
    response: Response,
    db: DbSession,
) -> AuthUserResponse:
    """Làm mới phiên bằng Refresh Token HttpOnly cookie (token rotation)."""
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME, "")
    result = AuthService(db).refresh(refresh_token)
    _set_auth_cookies(response, result)
    return result.user


@router.get(
    "/me",
    response_model=AuthUserResponse,
    status_code=status.HTTP_200_OK,
)
def get_me(auth: CurrentAuth) -> AuthUserResponse:
    """Lấy thông tin tài khoản hiện hành và mã CSRF đang có hiệu lực."""
    return AuthService.get_profile(auth.user, auth.csrf_token)


@router.post(
    "/logout",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
)
def logout(response: Response, actor: CurrentUser) -> MessageResponse:
    """Đăng xuất và xóa toàn bộ cookie phiên trên trình duyệt hiện tại."""
    _ = actor
    _clear_auth_cookies(response)
    return MessageResponse(message="Đã đăng xuất.")
