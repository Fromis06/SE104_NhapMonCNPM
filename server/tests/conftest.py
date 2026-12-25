"""Fixture dùng chung cho integration và concurrency test trên PostgreSQL test."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from alembic import command
from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import get_db
from app.main import create_app
from app.models import (
    Classroom,
    Rule,
    SchoolYear,
    Subject,
    TeachingAssignment,
    User,
)

SERVER_DIR = Path(__file__).resolve().parents[1]

MANAGER_USERNAME = "quanly"
MANAGER_PASSWORD = "Manager@123456"
TEACHER_USERNAME = "giaovien"
TEACHER_PASSWORD = "Teacher@123456"
INACTIVE_USERNAME = "taikhoankhoa"
INACTIVE_PASSWORD = "Locked@123456"

TRUNCATE_ALL_SQL = text(
    "TRUNCATE grades, audit_logs, teaching_assignments, enrollments, "
    "classrooms, students, subjects, users, rules, school_years "
    "RESTART IDENTITY CASCADE"
)


@dataclass(frozen=True)
class SeededContext:
    """Dữ liệu nền chuẩn cho các bài integration test."""

    year: SchoolYear
    class_10a1: Classroom
    class_10a2: Classroom
    class_11a1: Classroom
    subject_math: Subject
    subject_physics: Subject
    subject_chemistry: Subject
    manager: User
    teacher: User
    inactive_user: User


def validate_test_database_url() -> str:
    """Chốt chặn an toàn: buộc chạy trên PostgreSQL riêng có tên kết thúc bằng _test."""
    settings = get_settings()
    test_url = settings.test_database_url.strip()
    if not test_url:
        raise RuntimeError("Thiếu biến môi trường TEST_DATABASE_URL cho bộ kiểm thử.")
    if test_url == settings.database_url.strip():
        raise RuntimeError("TEST_DATABASE_URL không được trùng với DATABASE_URL.")

    parsed = make_url(test_url)
    if not parsed.drivername.startswith("postgresql"):
        raise RuntimeError(
            "Bộ test bắt buộc dùng PostgreSQL; cấm SQLite hoặc driver khác."
        )
    if not parsed.database or not parsed.database.endswith("_test"):
        raise RuntimeError(
            "Tên database của TEST_DATABASE_URL phải kết thúc bằng _test."
        )
    return test_url


@pytest.fixture(scope="session")
def test_engine() -> Iterator[Engine]:
    """Khởi tạo schema trên TEST_DATABASE_URL bằng Alembic một lần duy nhất."""
    test_url = validate_test_database_url()
    engine = create_engine(test_url, pool_pre_ping=True)

    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))

    alembic_cfg = Config(str(SERVER_DIR / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(SERVER_DIR / "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", test_url)
    command.upgrade(alembic_cfg, "head")

    yield engine
    engine.dispose()


@pytest.fixture
def db_session(test_engine: Engine) -> Iterator[Session]:
    """Cô lập mỗi integration test bằng transaction ngoài + SAVEPOINT rollback."""
    connection = test_engine.connect()
    outer_tx = connection.begin()
    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
    )
    try:
        yield session
    finally:
        session.close()
        outer_tx.rollback()
        connection.close()


@pytest.fixture
def seeded_data(db_session: Session) -> SeededContext:
    """Nạp dữ liệu nền gồm quy định, 1 năm học, 3 lớp, 3 môn và 3 tài khoản."""
    db_session.add(Rule(id=1))
    year = SchoolYear(name="2026-2027", admission_date=date(2026, 9, 1))
    db_session.add(year)
    db_session.flush()

    class_10a1 = Classroom(school_year_id=year.id, name="10A1", level=10)
    class_10a2 = Classroom(school_year_id=year.id, name="10A2", level=10)
    class_11a1 = Classroom(school_year_id=year.id, name="11A1", level=11)

    subject_math = Subject(name="Toán", is_active=True)
    subject_physics = Subject(name="Lý", is_active=True)
    subject_chemistry = Subject(name="Hóa", is_active=True)

    manager = User.provision(
        MANAGER_USERNAME,
        "Ban quản lý",
        "manager",
        hash_password(MANAGER_PASSWORD),
    )
    teacher = User.provision(
        TEACHER_USERNAME,
        "Giáo viên Toán",
        "teacher",
        hash_password(TEACHER_PASSWORD),
    )
    inactive_user = User.provision(
        INACTIVE_USERNAME,
        "Tài khoản bị khóa",
        "teacher",
        hash_password(INACTIVE_PASSWORD),
        is_active=False,
    )

    db_session.add_all(
        [
            class_10a1,
            class_10a2,
            class_11a1,
            subject_math,
            subject_physics,
            subject_chemistry,
            manager,
            teacher,
            inactive_user,
        ]
    )
    db_session.flush()

    db_session.add(
        TeachingAssignment(
            user_id=teacher.id,
            classroom_id=class_10a1.id,
            subject_id=subject_math.id,
        )
    )
    db_session.commit()

    return SeededContext(
        year=year,
        class_10a1=class_10a1,
        class_10a2=class_10a2,
        class_11a1=class_11a1,
        subject_math=subject_math,
        subject_physics=subject_physics,
        subject_chemistry=subject_chemistry,
        manager=manager,
        teacher=teacher,
        inactive_user=inactive_user,
    )


@pytest.fixture
def app_instance(db_session: Session) -> Iterator[FastAPI]:
    """Ứng dụng FastAPI gắn db_session đang được bao bọc trong SAVEPOINT."""
    application = create_app()

    def override_get_db() -> Iterator[Session]:
        yield db_session

    application.dependency_overrides[get_db] = override_get_db
    try:
        yield application
    finally:
        application.dependency_overrides.clear()


@pytest.fixture
def client(app_instance: FastAPI, seeded_data: SeededContext) -> Iterator[TestClient]:
    """TestClient đồng bộ kèm dữ liệu nền đã nạp sẵn."""
    _ = seeded_data
    with TestClient(app_instance, base_url="http://127.0.0.1:8104") as test_client:
        yield test_client


@pytest.fixture
def concurrency_env(
    test_engine: Engine,
) -> Iterator[tuple[FastAPI, sessionmaker[Session]]]:
    """Môi trường commit thật cho concurrency/seed test, dọn bằng TRUNCATE."""
    factory = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    with test_engine.begin() as conn:
        conn.execute(TRUNCATE_ALL_SQL)

    application = create_app()

    def override_get_db() -> Iterator[Session]:
        session = factory()
        try:
            yield session
        finally:
            session.close()

    application.dependency_overrides[get_db] = override_get_db
    try:
        yield application, factory
    finally:
        application.dependency_overrides.clear()
        with test_engine.begin() as conn:
            conn.execute(TRUNCATE_ALL_SQL)


def login_as(client: TestClient, username: str, password: str) -> dict[str, Any]:
    """Đăng nhập tài khoản và tự động gắn header X-CSRF-Token cho client."""
    response = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200, response.text
    payload: dict[str, Any] = response.json()
    client.headers["X-CSRF-Token"] = payload["csrf_token"]
    return payload
