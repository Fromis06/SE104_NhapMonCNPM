"""Unit test cho bất biến Domain Model, bảo mật JWT/bcrypt, LIKE escape và Pydantic."""

import json
import logging
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import UnauthorizedError
from app.core.logging import DevFormatter, JsonFormatter, request_id_var
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_csrf_token,
    verify_password,
)
from app.models.grade import Grade
from app.models.user import User
from app.repositories.utils import escape_like
from app.schemas.auth import LoginRequest
from app.schemas.grade import GradeUpdate
from app.schemas.rule import RuleUpdate
from app.schemas.student import StudentCreate
from app.services.audit_service import MAX_AUDIT_DETAIL_CHARS, AuditService
from app.services.student_service import age_on

pytestmark = pytest.mark.unit


def _test_settings() -> Settings:
    return Settings(
        app_env="test",
        database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school",
        test_database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school_test",
        jwt_secret="unit-test-secret-key-with-at-least-32-bytes",
        jwt_algorithm="HS256",
        access_token_expire_minutes=15,
        refresh_token_expire_days=7,
        cookie_secure=False,
        cors_origins="http://127.0.0.1:5173",
    )


def test_grade_average_round_half_up_and_null_handling():
    grade = Grade(enrollment_id=1, subject_id=1, semester=1)
    assert grade.average is None

    # (7.25 + 7.25 * 2) / 3 = 7.25 -> ROUND_HALF_UP thành 7.3 (khác round() mặc định)
    grade.replace_scores(Decimal("7.25"), Decimal("7.25"))
    assert grade.average == Decimal("7.3")

    # (6.00 + 8.00 * 2) / 3 = 7.3333... -> 7.3
    grade.replace_scores(Decimal("6.00"), Decimal("8.00"))
    assert grade.average == Decimal("7.3")

    # Điểm 0 hợp lệ và khác NULL
    grade.replace_scores(Decimal("0"), Decimal("0"))
    assert grade.average == Decimal("0.0")

    # Thiếu 1 cột điểm thì average trả None
    grade.replace_scores(Decimal("8.00"), None)
    assert grade.average is None


def test_grade_rejects_nan_infinity_and_out_of_range():
    grade = Grade(enrollment_id=1, subject_id=1, semester=1)
    for bad in (
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-0.01"),
        Decimal("10.01"),
    ):
        with pytest.raises(ValueError):
            grade.replace_scores(bad, Decimal("5.0"))


def test_age_on_exact_birthday_boundaries():
    admission = date(2026, 9, 1)
    assert age_on(date(2011, 9, 1), admission) == 15
    assert age_on(date(2011, 9, 2), admission) == 14
    assert age_on(date(2006, 9, 1), admission) == 20
    assert age_on(date(2005, 9, 1), admission) == 21


def test_user_provision_validates_role_and_hash():
    valid_hash = hash_password("StrongPass@2026")
    user = User.provision("gv_toan", "Nguyễn An", "teacher", valid_hash)
    assert user.username == "gv_toan"
    assert user.role == "teacher"
    assert user.is_active is True

    with pytest.raises(ValueError):
        User.provision("bad_role", "Admin", "superadmin", valid_hash)

    with pytest.raises(ValueError):
        User.provision("plain_pw", "Nguyễn An", "teacher", "plaintext-not-bcrypt")


def test_password_hashing_and_byte_limits():
    raw = "MatKhau@2026"
    hashed = hash_password(raw)
    assert verify_password(raw, hashed) is True
    assert verify_password("SaiMatKhau", hashed) is False

    # Nhỏ hơn 8 byte bị từ chối khi hash
    with pytest.raises(ValueError):
        hash_password("short")

    # Quá 72 byte UTF-8 (ký tự tiếng Việt đa byte) bị từ chối
    unicode_over_72 = "á" * 37  # 74 bytes UTF-8
    with pytest.raises(ValueError):
        hash_password(unicode_over_72)
    assert verify_password(unicode_over_72, hashed) is False


def test_jwt_access_and_refresh_tokens_enforce_type():
    settings = _test_settings()
    access = create_access_token(42, "csrf-abc", settings)
    refresh = create_refresh_token(42, settings)

    access_payload = decode_token(access, "access", settings)
    assert access_payload.user_id == 42
    assert access_payload.token_type == "access"
    assert access_payload.csrf == "csrf-abc"

    refresh_payload = decode_token(refresh, "refresh", settings)
    assert refresh_payload.user_id == 42
    assert refresh_payload.token_type == "refresh"
    assert refresh_payload.csrf is None

    # Dùng refresh token thay access token phải bị từ chối
    with pytest.raises(UnauthorizedError):
        decode_token(refresh, "access", settings)

    # Dùng access token thay refresh token phải bị từ chối
    with pytest.raises(UnauthorizedError):
        decode_token(access, "refresh", settings)

    assert verify_csrf_token("csrf-abc", "csrf-abc") is True
    assert verify_csrf_token("csrf-wrong", "csrf-abc") is False
    assert verify_csrf_token("", "") is False


def test_escape_like_escapes_wildcards():
    assert escape_like(r"100%_test\ok") == r"100\%\_test\\ok"


def test_pydantic_schemas_strict_validation():
    # Cấm trường thừa (extra="forbid")
    with pytest.raises(ValidationError):
        LoginRequest.model_validate(
            {"username": "quanly", "password": "abc", "extra_field": 1}
        )

    # Chặn mật khẩu > 72 bytes UTF-8 ngay tại Pydantic
    with pytest.raises(ValidationError):
        LoginRequest(username="quanly", password="á" * 37)

    # Chặn min_age > max_age tại RuleUpdate
    with pytest.raises(ValidationError):
        RuleUpdate(
            min_age=21,
            max_age=18,
            max_size=40,
            pass_score=Decimal("5.0"),
            version=1,
        )

    # Chặn NaN tại GradeUpdate
    with pytest.raises(ValidationError):
        GradeUpdate(
            enrollment_id=1,
            subject_id=1,
            semester=1,
            short_score=Decimal("NaN"),
            long_score=Decimal("8.0"),
        )

    # Chặn email sai định dạng tại StudentCreate
    with pytest.raises(ValidationError):
        StudentCreate(
            code="HS01",
            name="Nguyễn Văn A",
            gender="Nam",
            birth_date=date(2011, 1, 1),
            address="TP.HCM",
            email="khong-phai-email",
            school_year_id=1,
        )


def test_settings_rejects_weak_jwt_secret_and_wildcard_cors():
    with pytest.raises(ValidationError):
        Settings(
            database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school",
            jwt_secret="too-short",
        )

    bad_cors = Settings(
        database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school",
        jwt_secret="unit-test-secret-key-with-at-least-32-bytes",
        cors_origins="*,http://127.0.0.1:5173",
    )
    with pytest.raises(ValueError):
        _ = bad_cors.cors_origin_list


def test_logging_formatters_include_request_id_and_valid_json():
    token = request_id_var.set("req-unit-999")
    try:
        record = logging.LogRecord(
            name="app.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="grade_saved",
            args=(),
            exc_info=None,
        )
        json_line = JsonFormatter().format(record)
        parsed = json.loads(json_line)
        assert parsed["level"] == "INFO"
        assert parsed["logger"] == "app.test"
        assert parsed["request_id"] == "req-unit-999"
        assert parsed["message"] == "grade_saved"
        assert "timestamp" in parsed

        dev_line = DevFormatter().format(record)
        assert "[req-unit-999]" in dev_line
        assert "grade_saved" in dev_line
    finally:
        request_id_var.reset(token)


def test_audit_service_keeps_valid_json_when_detail_exceeds_limit():
    fake_db = MagicMock()
    AuditService(fake_db).record(1, "change_rules", {"note": "ữ" * 2500})
    saved_log = fake_db.add.call_args.args[0]
    assert len(saved_log.detail) <= MAX_AUDIT_DETAIL_CHARS
    parsed = json.loads(saved_log.detail)
    assert parsed["truncated"] is True
    assert isinstance(parsed["summary"], str)
