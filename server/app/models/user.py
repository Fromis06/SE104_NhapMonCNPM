"""ORM model cho bảng users với bảo vệ thuộc tính nhạy cảm."""

from sqlalchemy import BigInteger, Boolean, CheckConstraint, Identity, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

VALID_ROLES = frozenset({"manager", "teacher"})


class User(Base):
    """Tài khoản hai vai trò Ban quản lý (manager) và Giáo viên (teacher)."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('manager', 'teacher')", name="role_valid"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    _role: Mapped[str] = mapped_column("role", String(20), nullable=False)
    _password_hash: Mapped[str] = mapped_column(
        "password_hash", String(100), nullable=False
    )
    _is_active: Mapped[bool] = mapped_column(
        "is_active", Boolean, default=True, server_default=text("true"), nullable=False
    )

    @property
    def role(self) -> str:
        """Đọc vai trò hiện hành của tài khoản."""
        return self._role

    @property
    def is_active(self) -> bool:
        """Đọc trạng thái kích hoạt của tài khoản."""
        return self._is_active

    @property
    def password_hash(self) -> str:
        """Đọc chuỗi băm bcrypt phục vụ xác thực nội bộ."""
        return self._password_hash

    def deactivate(self) -> None:
        """Khóa tài khoản người dùng mà vẫn giữ lịch sử kiểm toán."""
        self._is_active = False

    @classmethod
    def provision(
        cls,
        username: str,
        name: str,
        role: str,
        password_hash: str,
        *,
        is_active: bool = True,
    ) -> "User":
        """Khởi tạo tài khoản hợp lệ sau khi đã kiểm tra vai trò và băm mật khẩu."""
        if role not in VALID_ROLES:
            raise ValueError("Vai trò người dùng không hợp lệ.")
        if not password_hash.startswith("$2"):
            raise ValueError("Mật khẩu phải ở dạng băm bcrypt hợp lệ.")
        return cls(
            username=username,
            name=name,
            _role=role,
            _password_hash=password_hash,
            _is_active=is_active,
        )
