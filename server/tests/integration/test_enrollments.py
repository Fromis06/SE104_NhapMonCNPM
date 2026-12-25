"""Integration test cho UC02 (Xếp lớp, kiểm tra sĩ số QĐ2 và chuyển lớp)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Grade, Student
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    TEACHER_PASSWORD,
    TEACHER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def _create_students(db: Session, count: int) -> list[Student]:
    students = [
        Student(
            code=f"HS_E{idx:03d}",
            name=f"Học sinh {idx}",
            gender="Nam",
            birth_date=date(2010, 5, 1),
            address="TP.HCM",
            email=f"e{idx}@thpt.edu.vn",
        )
        for idx in range(1, count + 1)
    ]
    db.add_all(students)
    db.commit()
    return students


def test_place_student_enforces_max_size_40_and_rejects_duplicate(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    students = _create_students(db_session, 41)

    for student in students[:40]:
        res = client.post(
            "/api/v1/enrollments",
            json={
                "student_id": student.id,
                "classroom_id": seeded_data.class_10a1.id,
            },
        )
        assert res.status_code == 200

    # Học sinh thứ 41 vượt sĩ số tối đa -> 409 Conflict
    overflow = client.post(
        "/api/v1/enrollments",
        json={
            "student_id": students[40].id,
            "classroom_id": seeded_data.class_10a1.id,
        },
    )
    assert overflow.status_code == 409
    assert overflow.json()["error"]["code"] == "CLASS_CAPACITY_EXCEEDED"

    # Xếp trùng học sinh đã có trong chính lớp 10A1 -> 409 Conflict
    duplicate = client.post(
        "/api/v1/enrollments",
        json={
            "student_id": students[0].id,
            "classroom_id": seeded_data.class_10a1.id,
        },
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "STUDENT_ALREADY_IN_CLASS"


def test_transfer_ungraded_succeeds_and_graded_returns_409(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    students = _create_students(db_session, 2)

    # Học sinh 1: xếp vào 10A1 rồi chuyển sang 10A2 khi chưa có điểm -> 200 OK
    first = client.post(
        "/api/v1/enrollments",
        json={"student_id": students[0].id, "classroom_id": seeded_data.class_10a1.id},
    )
    assert first.status_code == 200
    transfer_ok = client.post(
        "/api/v1/enrollments",
        json={"student_id": students[0].id, "classroom_id": seeded_data.class_10a2.id},
    )
    assert transfer_ok.status_code == 200
    assert transfer_ok.json()["classroom_id"] == seeded_data.class_10a2.id

    # Học sinh 2: xếp vào 10A1, có điểm, rồi thử chuyển sang 10A2 -> 409 Conflict
    second = client.post(
        "/api/v1/enrollments",
        json={"student_id": students[1].id, "classroom_id": seeded_data.class_10a1.id},
    )
    assert second.status_code == 200
    enrollment_id = second.json()["id"]

    grade = Grade(
        enrollment_id=enrollment_id,
        subject_id=seeded_data.subject_math.id,
        semester=1,
    )
    grade.replace_scores(Decimal("8.0"), Decimal("8.0"))
    db_session.add(grade)
    db_session.commit()

    transfer_blocked = client.post(
        "/api/v1/enrollments",
        json={"student_id": students[1].id, "classroom_id": seeded_data.class_10a2.id},
    )
    assert transfer_blocked.status_code == 409
    assert transfer_blocked.json()["error"]["code"] == "STUDENT_HAS_GRADES"


def test_place_student_forbidden_for_teacher(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    students = _create_students(db_session, 1)
    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)
    res = client.post(
        "/api/v1/enrollments",
        json={"student_id": students[0].id, "classroom_id": seeded_data.class_10a1.id},
    )
    assert res.status_code == 403
