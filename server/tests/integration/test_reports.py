"""Integration test cho UC05 (Báo cáo tổng kết môn BM5.1 và học kỳ BM5.2)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Enrollment, Grade, Student
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    TEACHER_PASSWORD,
    TEACHER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def test_subject_and_semester_reports_missing_empty_boundary_and_rule_update(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    # 10A1: 2 HS (1 đạt biên 5.0, 1 trượt 4.9); 10A2: 1 HS thiếu điểm; 11A1: rỗng
    students = [
        Student(
            code=f"HS_R{i}",
            name=f"Học sinh R{i}",
            gender="Nam",
            birth_date=date(2010, 3, i),
            address="TP.HCM",
            email=f"r{i}@thpt.edu.vn",
        )
        for i in (1, 2, 3)
    ]
    db_session.add_all(students)
    db_session.flush()

    e1 = Enrollment(
        student_id=students[0].id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a1.id,
    )
    e2 = Enrollment(
        student_id=students[1].id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a1.id,
    )
    e3 = Enrollment(
        student_id=students[2].id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a2.id,
    )
    db_session.add_all([e1, e2, e3])
    db_session.flush()

    # Đủ 3 môn cho e1 (TB = 5.0 đúng ngưỡng đạt) và e2 (TB = 4.9 trượt)
    for subj in (
        seeded_data.subject_math,
        seeded_data.subject_physics,
        seeded_data.subject_chemistry,
    ):
        g1 = Grade(enrollment_id=e1.id, subject_id=subj.id, semester=1)
        g1.replace_scores(Decimal("5.0"), Decimal("5.0"))
        g2 = Grade(enrollment_id=e2.id, subject_id=subj.id, semester=1)
        g2.replace_scores(Decimal("4.9"), Decimal("4.9"))
        db_session.add_all([g1, g2])

    # e3 ở 10A2 mới chỉ có điểm 15 phút môn Toán (thiếu 1 tiết -> thiếu điểm)
    g3 = Grade(
        enrollment_id=e3.id,
        subject_id=seeded_data.subject_math.id,
        semester=1,
    )
    g3.replace_scores(Decimal("8.0"), None)
    db_session.add(g3)
    db_session.commit()

    # Manager xem BM5.1 (môn Toán)
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    bm51 = client.get(
        "/api/v1/reports",
        params={
            "school_year_id": seeded_data.year.id,
            "semester": 1,
            "subject_id": seeded_data.subject_math.id,
        },
    )
    assert bm51.status_code == 200
    body51 = bm51.json()
    assert body51["rule_version"] == 1
    assert Decimal(body51["pass_score"]) == Decimal("5.00")

    rows51 = {row["classroom_name"]: row for row in body51["items"]}
    assert rows51["10A1"]["size"] == 2
    assert rows51["10A1"]["complete"] == 2
    assert rows51["10A1"]["missing"] == 0
    assert rows51["10A1"]["passed"] == 1
    assert Decimal(rows51["10A1"]["rate"]) == Decimal("50.0")

    assert rows51["10A2"]["size"] == 1
    assert rows51["10A2"]["missing"] == 1
    assert rows51["10A2"]["rate"] is None

    assert rows51["11A1"]["size"] == 0
    assert rows51["11A1"]["rate"] is None

    # Manager nâng ngưỡng điểm đạt lên 6.0 qua QĐ6 -> BM5.2 cập nhật ngay version=2
    update_rule = client.put(
        "/api/v1/rules",
        json={
            "min_age": 15,
            "max_age": 20,
            "max_size": 40,
            "pass_score": "6.00",
            "version": 1,
        },
    )
    assert update_rule.status_code == 200

    bm52 = client.get(
        "/api/v1/reports",
        params={"school_year_id": seeded_data.year.id, "semester": 1},
    )
    assert bm52.status_code == 200
    body52 = bm52.json()
    assert body52["rule_version"] == 2
    assert Decimal(body52["pass_score"]) == Decimal("6.00")
    rows52 = {row["classroom_name"]: row for row in body52["items"]}
    assert rows52["10A1"]["passed"] == 0
    assert Decimal(rows52["10A1"]["rate"]) == Decimal("0.0")

    # Giáo viên chỉ thấy lớp 10A1 khi xem BM5.1 môn Toán và bị chặn 403 ở môn Lý
    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)
    teacher_math = client.get(
        "/api/v1/reports",
        params={
            "school_year_id": seeded_data.year.id,
            "semester": 1,
            "subject_id": seeded_data.subject_math.id,
        },
    )
    assert teacher_math.status_code == 200
    assert [row["classroom_name"] for row in teacher_math.json()["items"]] == ["10A1"]

    teacher_physics = client.get(
        "/api/v1/reports",
        params={
            "school_year_id": seeded_data.year.id,
            "semester": 1,
            "subject_id": seeded_data.subject_physics.id,
        },
    )
    assert teacher_physics.status_code == 403
