"""Concurrency test: 2 luồng cùng xếp 2 học sinh vào 1 chỗ trống cuối cùng."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import hash_password
from app.models import Classroom, Enrollment, Rule, SchoolYear, Student, User
from tests.conftest import MANAGER_PASSWORD, MANAGER_USERNAME, login_as

pytestmark = pytest.mark.concurrency


def test_concurrent_enrollment_for_last_seat_allows_exactly_one(
    concurrency_env: tuple[FastAPI, sessionmaker[Session]],
):
    app_instance, factory = concurrency_env

    # Chuẩn bị lớp có max_size = 1 và 2 học sinh cùng tranh chấp chỗ cuối cùng
    with factory() as session:
        session.add(Rule(id=1, max_size=1))
        year = SchoolYear(name="2026-2027", admission_date=date(2026, 9, 1))
        session.add(year)
        session.flush()

        classroom = Classroom(school_year_id=year.id, name="10A1", level=10)
        manager = User.provision(
            MANAGER_USERNAME,
            "Ban quản lý",
            "manager",
            hash_password(MANAGER_PASSWORD),
        )
        s1 = Student(
            code="HS_C1",
            name="Học sinh Tranh chấp 1",
            gender="Nam",
            birth_date=date(2010, 5, 1),
            address="TP.HCM",
            email="c1@thpt.edu.vn",
        )
        s2 = Student(
            code="HS_C2",
            name="Học sinh Tranh chấp 2",
            gender="Nữ",
            birth_date=date(2010, 5, 2),
            address="TP.HCM",
            email="c2@thpt.edu.vn",
        )
        session.add_all([classroom, manager, s1, s2])
        session.commit()
        classroom_id = classroom.id
        student_ids = (s1.id, s2.id)

    barrier = Barrier(2)

    def enroll_worker(student_id: int) -> int:
        with TestClient(
            app_instance, base_url="http://127.0.0.1:8104"
        ) as worker_client:
            login_as(worker_client, MANAGER_USERNAME, MANAGER_PASSWORD)
            barrier.wait()
            response = worker_client.post(
                "/api/v1/enrollments",
                json={"student_id": student_id, "classroom_id": classroom_id},
            )
            return response.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        statuses = sorted(executor.map(enroll_worker, student_ids))

    assert statuses == [200, 409]

    with factory() as session:
        enrolled_count = session.scalar(
            select(func.count())
            .select_from(Enrollment)
            .where(Enrollment.classroom_id == classroom_id)
        )
        assert enrolled_count == 1
