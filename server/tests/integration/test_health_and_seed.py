"""Integration test cho /health, X-Request-ID, ErrorResponse và script setup_demo."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db.session import get_db
from app.models import Classroom, Grade, Student, Subject
from scripts import setup_demo
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def test_health_endpoint_and_request_id_correlation(client: TestClient):
    res = client.get("/health", headers={"X-Request-ID": "req-test-001"})
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}
    assert res.headers["X-Request-ID"] == "req-test-001"

    auto_res = client.get("/health")
    assert auto_res.status_code == 200
    assert len(auto_res.headers["X-Request-ID"]) >= 32


def test_health_returns_503_when_database_fails(app_instance: FastAPI):
    broken_db = MagicMock()
    broken_db.execute.side_effect = OperationalError("SELECT 1", {}, Exception("down"))

    def override_broken_db():
        yield broken_db

    app_instance.dependency_overrides[get_db] = override_broken_db
    with TestClient(app_instance, base_url="http://127.0.0.1:8104") as broken_client:
        res = broken_client.get("/health")
    assert res.status_code == 503
    assert res.json() == {"status": "error", "database": "unavailable"}


def test_not_found_checks_on_students_and_grades_queries(
    client: TestClient, seeded_data: SeededContext
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    missing_year = client.get("/api/v1/students", params={"school_year_id": 999999})
    assert missing_year.status_code == 404
    assert missing_year.json()["error"]["code"] == "SCHOOL_YEAR_NOT_FOUND"

    missing_class = client.get(
        "/api/v1/grades",
        params={
            "classroom_id": 999999,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
        },
    )
    assert missing_class.status_code == 404
    assert missing_class.json()["error"]["code"] == "CLASSROOM_NOT_FOUND"


def test_error_response_envelope_format_on_401_and_404(client: TestClient):
    unauth = client.get("/api/v1/catalog")
    assert unauth.status_code == 401
    err = unauth.json()["error"]
    assert set(err.keys()) == {"code", "message", "details"}
    assert isinstance(err["code"], str) and err["code"]

    not_found = client.get("/api/v1/khong-ton-tai")
    assert not_found.status_code == 404
    err_404 = not_found.json()["error"]
    assert err_404["code"] == "HTTP_404"


def test_setup_demo_seed_is_idempotent_and_counts_match(
    concurrency_env: tuple[object, sessionmaker[Session]],
    tmp_path: Path,
):
    _, factory = concurrency_env

    with factory() as session:
        setup_demo.seed(session, reset=True, base_dir=tmp_path)
    # Gọi lại lần 2 không reset -> idempotent, không nhân đôi bản ghi
    with factory() as session:
        setup_demo.seed(session, reset=False, base_dir=tmp_path)

    with factory() as session:
        assert session.scalar(select(func.count()).select_from(Student)) == 36
        assert session.scalar(select(func.count()).select_from(Classroom)) == 9
        assert session.scalar(select(func.count()).select_from(Subject)) == 9
        assert session.scalar(select(func.count()).select_from(Grade)) == 648

    accounts_file = tmp_path / ".local" / "demo-accounts.txt"
    assert accounts_file.is_file()
    assert setup_demo.DEMO_MANAGER_USER in accounts_file.read_text(encoding="utf-8")


def test_setup_demo_main_refuses_production_env():
    prod_settings = Settings(
        app_env="production",
        database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school",
        test_database_url="postgresql+psycopg://u:p@127.0.0.1:5544/school_test",
        jwt_secret="prod-test-secret-key-with-at-least-32-bytes",
    )
    with (
        patch.object(setup_demo, "get_settings", return_value=prod_settings),
        pytest.raises(RuntimeError, match="production"),
    ):
        setup_demo.main()
