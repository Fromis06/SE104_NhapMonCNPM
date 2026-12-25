"""Tiện ích dùng chung cho tầng Repository."""


def escape_like(value: str) -> str:
    r"""Escape các ký tự đại diện LIKE/ILIKE (\, %, _) trước khi ghép truy vấn."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
