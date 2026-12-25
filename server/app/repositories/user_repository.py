"""Repository truy vấn bảng users."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Đóng gói truy vấn SQLAlchemy cho thực thể User."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_by_id(self, user_id: int) -> User | None:
        """Tìm tài khoản theo khóa chính."""
        return self._db.get(User, user_id)

    def get_by_username(self, username: str) -> User | None:
        """Tìm tài khoản theo tên đăng nhập duy nhất."""
        return self._db.scalar(select(User).where(User.username == username))

    def add(self, user: User) -> User:
        """Thêm tài khoản mới vào session (chưa commit)."""
        self._db.add(user)
        self._db.flush()
        return user
