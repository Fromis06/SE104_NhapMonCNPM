"""Cấu hình logging chuẩn (JSON cho production, văn bản có request_id cho dev)."""

import json
import logging
import sys
from contextvars import ContextVar
from datetime import UTC, datetime

request_id_var: ContextVar[str] = ContextVar("request_id", default="-")


class JsonFormatter(logging.Formatter):
    """Định dạng bản ghi log thành một dòng JSON chuẩn phục vụ vận hành."""

    def format(self, record: logging.LogRecord) -> str:
        """Chuyển đổi LogRecord sang chuỗi JSON kèm request_id và thời gian UTC."""
        payload: dict[str, object] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_var.get(),
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


class DevFormatter(logging.Formatter):
    """Định dạng log dễ đọc cho môi trường phát triển cục bộ kèm [request_id]."""

    def format(self, record: logging.LogRecord) -> str:
        """Định dạng văn bản chứa thời gian, mức log, request_id và nội dung."""
        ts = datetime.now(UTC).strftime("%H:%M:%S")
        rid = request_id_var.get()
        msg = record.getMessage()
        base = f"{ts} {record.levelname:<8} [{rid}] {record.name}: {msg}"
        if record.exc_info:
            return f"{base}\n{self.formatException(record.exc_info)}"
        return base


def configure_logging(app_env: str = "development") -> None:
    """Thiết lập handler chuẩn ra stdout theo môi trường chạy."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter() if app_env == "production" else DevFormatter())
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(logging.INFO)
