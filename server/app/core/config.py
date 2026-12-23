"""Quản lý cấu hình ứng dụng bằng Pydantic Settings."""

from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"
_SERVER_ENV = Path(__file__).resolve().parents[2] / ".env"
_ENV_FILES = tuple(str(p) for p in (_ROOT_ENV, _SERVER_ENV) if p.is_file()) or (".env",)

ALLOWED_JWT_ALGORITHMS = frozenset({"HS256", "HS384", "HS512"})


class Settings(BaseSettings):
    """Cấu hình bất biến đọc từ biến môi trường và tệp .env."""

    model_config = SettingsConfigDict(
        env_file=_ENV_FILES,
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    app_env: str = "development"
    database_url: str
    test_database_url: str = ""
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    cookie_secure: bool = False
    cors_origins: str = (
        "http://127.0.0.1:5173,http://localhost:5173,http://127.0.0.1:8104"
    )

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, value: str) -> str:
        """Từ chối khóa bí mật yếu ngay lúc khởi chạy ứng dụng."""
        if len(value) < 32:
            raise ValueError("JWT_SECRET phải có tối thiểu 32 ký tự.")
        return value

    @field_validator("jwt_algorithm")
    @classmethod
    def validate_jwt_algorithm(cls, value: str) -> str:
        """Chỉ chấp nhận các thuật toán ký JWT an toàn nằm trong whitelist."""
        if value not in ALLOWED_JWT_ALGORITHMS:
            raise ValueError(f"JWT_ALGORITHM không hợp lệ: {value}.")
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        """Tách chuỗi CORS_ORIGINS thành danh sách origin hợp lệ, cấm wildcard."""
        origins = [
            item.strip() for item in self.cors_origins.split(",") if item.strip()
        ]
        if "*" in origins:
            raise ValueError(
                "Không được cấu hình wildcard '*' khi bật allow_credentials=True."
            )
        return origins


@lru_cache
def get_settings() -> Settings:
    """Khởi tạo cấu hình lười dùng chung toàn tiến trình."""
    return Settings()
