"""Xuất đặc tả OpenAPI từ ứng dụng FastAPI sang docs/openapi.json."""

import json
from pathlib import Path

from app.main import app

OUT_PATH = Path(__file__).resolve().parents[2] / "docs" / "openapi.json"


def main() -> None:
    """Ghi schema OpenAPI định dạng gọn vào docs/openapi.json."""
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema = app.openapi()
    OUT_PATH.write_text(
        json.dumps(schema, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Exported OpenAPI schema to {OUT_PATH}")


if __name__ == "__main__":
    main()
