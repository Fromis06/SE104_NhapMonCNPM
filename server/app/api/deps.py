"""Các FastAPI Dependency dùng chung (DbSession, CurrentUser, ManagerUser)."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError
from app.core.security import ACCESS_COOKIE_NAME
from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import AuthContext, AuthService

DbSession = Annotated[Session, Depends(get_db)]


def get_auth_context(request: Request, db: DbSession) -> AuthContext:
    """Ủy quyền xác thực Access Token và CSRF cho tầng AuthService."""
    return AuthService(db).authenticate_access(
        request.cookies.get(ACCESS_COOKIE_NAME, ""),
        method=request.method,
        provided_csrf=request.headers.get("X-CSRF-Token", ""),
    )


CurrentAuth = Annotated[AuthContext, Depends(get_auth_context)]


def get_current_user(auth: CurrentAuth) -> User:
    """Trích xuất tài khoản người dùng hiện tại từ ngữ cảnh xác thực."""
    return auth.user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_manager(actor: CurrentUser) -> User:
    """Dependency kiểm tra bắt buộc vai trò Ban quản lý (RBAC)."""
    if actor.role != "manager":
        raise ForbiddenError(
            "Chỉ ban quản lý được thực hiện thao tác này.",
            code="MANAGER_REQUIRED",
        )
    return actor


ManagerUser = Annotated[User, Depends(require_manager)]
