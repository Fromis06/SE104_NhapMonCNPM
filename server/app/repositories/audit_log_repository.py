"""Repository truy vấn bảng audit_logs."""

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    """Đóng gói thao tác thêm bản ghi nhật ký kiểm toán."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo repository với Session đồng bộ hiện hành."""
        self._db = db

    def add(self, entry: AuditLog) -> AuditLog:
        """Đưa bản ghi audit vào cùng transaction hiện tại (không commit)."""
        self._db.add(entry)
        return entry
