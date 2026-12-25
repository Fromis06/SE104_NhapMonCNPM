"""Dịch vụ ghi nhật ký kiểm toán nguyên tử trong cùng transaction nghiệp vụ."""

import json
from typing import Any

from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository

MAX_AUDIT_DETAIL_CHARS = 2000


class AuditService:
    """Đóng gói việc định dạng JSON và lưu bản ghi audit_logs (không tự commit)."""

    def __init__(self, db: Session) -> None:
        """Khởi tạo AuditService gắn với Session của transaction hiện tại."""
        self._repo = AuditLogRepository(db)

    def record(self, user_id: int, action: str, detail: dict[str, Any]) -> None:
        """Thêm bản ghi nhật ký JSON hợp lệ vào cùng transaction nghiệp vụ."""
        serialized = json.dumps(detail, ensure_ascii=False, default=str)
        if len(serialized) > MAX_AUDIT_DETAIL_CHARS:
            # Luôn giữ nguyên định dạng JSON hợp lệ ngay cả khi cần rút gọn nội dung.
            summary = serialized[: MAX_AUDIT_DETAIL_CHARS - 200]
            serialized = json.dumps(
                {"truncated": True, "summary": summary},
                ensure_ascii=False,
            )
            while len(serialized) > MAX_AUDIT_DETAIL_CHARS:
                summary = summary[:-100]
                serialized = json.dumps(
                    {"truncated": True, "summary": summary},
                    ensure_ascii=False,
                )
        self._repo.add(AuditLog(user_id=user_id, action=action, detail=serialized))
