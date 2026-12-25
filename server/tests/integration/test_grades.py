"""Integration test cho UC04 (Nhận bảng điểm môn học BM4 và phân công giảng dạy)."""

import json
from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog, Enrollment, Student
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    TEACHER_PASSWORD,
    TEACHER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def _enroll_student(
    db: Session, seeded: SeededContext, *, code: str, classroom_id: int
) -> Enrollment:
    student = Student(
        code=code,
        name=f"Học sinh {code}",
        gender="Nam",
        birth_date=date(2010, 4, 15),
        address="TP.HCM",
        email=f"{code.lower()}@thpt.edu.vn",
    )
    db.add(student)
    db.flush()
    enrollment = Enrollment(
        student_id=student.id,
        school_year_id=seeded.year.id,
        classroom_id=classroom_id,
    )
    db.add(enrollment)
    db.commit()
    return enrollment


def test_gradebook_decimal_round_half_up_and_audit_before_after(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    enrollment = _enroll_student(
        db_session,
        seeded_data,
        code="HS_G1",
        classroom_id=seeded_data.class_10a1.id,
    )

    # Giáo viên được phân công (10A1, Toán) nhập điểm -> 200 OK
    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)
    save1 = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
            "short_score": "7.25",
            "long_score": "7.25",
        },
    )
    assert save1.status_code == 200
    assert Decimal(save1.json()["average"]) == Decimal("7.3")

    # Cập nhật lại điểm để kiểm tra audit snapshot before/after
    save2 = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
            "short_score": "9.00",
            "long_score": None,
        },
    )
    assert save2.status_code == 200
    assert save2.json()["average"] is None

    # Đọc bảng điểm BM4
    board = client.get(
        "/api/v1/grades",
        params={
            "classroom_id": seeded_data.class_10a1.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
        },
    )
    assert board.status_code == 200
    rows = board.json()
    assert len(rows) == 1
    assert rows[0]["code"] == "HS_G1"
    assert Decimal(rows[0]["short_score"]) == Decimal("9.00")
    assert rows[0]["long_score"] is None
    assert rows[0]["average"] is None

    # Audit log chứa before/after JSON hợp lệ
    logs = db_session.scalars(
        select(AuditLog)
        .where(AuditLog.action == "save_grade")
        .order_by(AuditLog.id.asc())
    ).all()
    assert len(logs) == 2
    second_detail = json.loads(logs[1].detail)
    assert second_detail["before"]["short_score"] == "7.25"
    assert second_detail["after"]["short_score"] == "9.00"
    assert second_detail["after"]["long_score"] is None


def test_grade_teacher_scoping_validation_and_inactive_subject(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    enrollment_10a1 = _enroll_student(
        db_session,
        seeded_data,
        code="HS_G2",
        classroom_id=seeded_data.class_10a1.id,
    )
    enrollment_10a2 = _enroll_student(
        db_session,
        seeded_data,
        code="HS_G3",
        classroom_id=seeded_data.class_10a2.id,
    )

    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)

    # Giáo viên không được phân công môn Lý ở 10A1 -> 403
    wrong_subject = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment_10a1.id,
            "subject_id": seeded_data.subject_physics.id,
            "semester": 1,
            "short_score": "8.0",
            "long_score": "8.0",
        },
    )
    assert wrong_subject.status_code == 403

    # Giáo viên không được phân công lớp 10A2 -> 403
    wrong_class = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment_10a2.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
            "short_score": "8.0",
            "long_score": "8.0",
        },
    )
    assert wrong_class.status_code == 403

    # Điểm vượt ngưỡng 10 -> 422
    invalid_score = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment_10a1.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
            "short_score": "10.5",
            "long_score": "8.0",
        },
    )
    assert invalid_score.status_code == 422

    # Manager ngừng môn Toán -> chặn nhập điểm mới (400)
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    disable = client.put(
        f"/api/v1/subjects/{seeded_data.subject_math.id}",
        json={"name": "Toán", "is_active": False},
    )
    assert disable.status_code == 200

    blocked = client.put(
        "/api/v1/grades",
        json={
            "enrollment_id": enrollment_10a1.id,
            "subject_id": seeded_data.subject_math.id,
            "semester": 1,
            "short_score": "7.0",
            "long_score": "7.0",
        },
    )
    assert blocked.status_code == 400
    assert blocked.json()["error"]["code"] == "SUBJECT_INACTIVE"
