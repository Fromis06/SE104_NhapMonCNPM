"""Repository truy vấn bảng rules."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.rule import Rule


class RuleRepository:
    """Đóng gói truy vấn cấu hình quy định hiện hành (singleton id = 1)."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def get_current(self) -> Rule | None:
        """Đọc dòng quy định hiện hành không khóa."""
        return self._db.get(Rule, 1)

    def get_for_update(self) -> Rule | None:
        """Khóa dòng quy định bằng SELECT ... FOR UPDATE trong transaction."""
        return self._db.scalar(select(Rule).where(Rule.id == 1).with_for_update())
