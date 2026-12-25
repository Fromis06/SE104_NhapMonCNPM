"""Integration test cho UC01 (Tiếp nhận học sinh) và UC03 (Tra cứu học sinh)."""

from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog, Enrollment, Grade, Student
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    TEACHER_PASSWORD,
    TEACHER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def _student_payload(
    year_id: int,
    *,
    code: str = "HS1001",
    name: str = "Nguyễn Minh Anh",
    birth_date: str = "2011-09-01",
) -> dict[str, object]:
    return {
        "code": code,
        "name": name,
        "gender": "Nữ",
        "birth_date": birth_date,
        "address": "128 Nguyễn Trãi, Q.5",
        "email": f"{code.lower()}@thpt.edu.vn",
        "school_year_id": year_id,
    }


def test_admit_student_age_boundaries_and_audit_log(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)

    # Đúng biên 15 tuổi và 20 tuổi (mốc 2026-09-01) -> 201 Created
    res_15 = client.post(
        "/api/v1/students",
        json=_student_payload(
            seeded_data.year.id, code="HS15", birth_date="2011-09-01"
        ),
    )
    assert res_15.status_code == 201
    assert res_15.json()["code"] == "HS15"

    res_20 = client.post(
        "/api/v1/students",
        json=_student_payload(
            seeded_data.year.id, code="HS20", birth_date="2006-09-01"
        ),
    )
    assert res_20.status_code == 201

    # Ngoài biên 14 tuổi và 21 tuổi -> 400 Bad Request
    res_14 = client.post(
        "/api/v1/students",
        json=_student_payload(
            seeded_data.year.id, code="HS14", birth_date="2011-09-02"
        ),
    )
    assert res_14.status_code == 400
    assert res_14.json()["error"]["code"] == "STUDENT_AGE_OUT_OF_RANGE"

    res_21 = client.post(
        "/api/v1/students",
        json=_student_payload(
            seeded_data.year.id, code="HS21", birth_date="2005-09-01"
        ),
    )
    assert res_21.status_code == 400

    # Trùng mã học sinh -> 409 Conflict
    dup = client.post(
        "/api/v1/students",
        json=_student_payload(
            seeded_data.year.id, code="HS15", birth_date="2011-01-01"
        ),
    )
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "STUDENT_CODE_EXISTS"

    # Kiểm tra audit_logs đã ghi đủ 2 bản ghi admit_student
    logs = db_session.scalars(
        select(AuditLog).where(AuditLog.action == "admit_student")
    ).all()
    assert len(logs) == 2


def test_admit_student_forbidden_for_teacher(
    client: TestClient, seeded_data: SeededContext
):
    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)
    res = client.post(
        "/api/v1/students",
        json=_student_payload(seeded_data.year.id, code="HS_TEACHER"),
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "MANAGER_REQUIRED"


def test_search_students_pagination_like_escape_averages_and_teacher_scope(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    # Tạo 3 học sinh: 2 học sinh ở 10A1 (1 tên có ký tự đặc biệt %_), 1 học sinh ở 10A2
    s1 = Student(
        code="HS_A1",
        name="Trần 100%_ĐặcBiệt",
        gender="Nam",
        birth_date=seeded_data.year.admission_date.replace(year=2010),
        address="Q.1",
        email="a1@thpt.edu.vn",
    )
    s2 = Student(
        code="HS_A2",
        name="Lê Bình Thường",
        gender="Nữ",
        birth_date=seeded_data.year.admission_date.replace(year=2010),
        address="Q.3",
        email="a2@thpt.edu.vn",
    )
    s3 = Student(
        code="HS_B1",
        name="Phạm Lớp Khác",
        gender="Nam",
        birth_date=seeded_data.year.admission_date.replace(year=2010),
        address="Q.5",
        email="b1@thpt.edu.vn",
    )
    db_session.add_all([s1, s2, s3])
    db_session.flush()

    e1 = Enrollment(
        student_id=s1.id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a1.id,
    )
    e2 = Enrollment(
        student_id=s2.id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a1.id,
    )
    e3 = Enrollment(
        student_id=s3.id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a2.id,
    )
    db_session.add_all([e1, e2, e3])
    db_session.flush()

    # Đủ 3 môn HK1 với điểm 0 cho s1 (0.0 != NULL); HK2 thiếu môn -> None
    for subj in (
        seeded_data.subject_math,
        seeded_data.subject_physics,
        seeded_data.subject_chemistry,
    ):
        g1 = Grade(enrollment_id=e1.id, subject_id=subj.id, semester=1)
        g1.replace_scores(Decimal("0"), Decimal("0"))
        db_session.add(g1)
    g2_partial = Grade(
        enrollment_id=e1.id,
        subject_id=seeded_data.subject_math.id,
        semester=2,
    )
    g2_partial.replace_scores(Decimal("9"), Decimal("9"))
    db_session.add(g2_partial)
    db_session.commit()

    # Manager tìm với ký tự đặc biệt "%_" chỉ khớp đúng s1
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    special = client.get(
        "/api/v1/students",
        params={"school_year_id": seeded_data.year.id, "search": "100%_"},
    )
    assert special.status_code == 200
    data = special.json()
    assert data["total"] == 1
    assert data["items"][0]["code"] == "HS_A1"
    assert data["items"][0]["classroom_name"] == "10A1"
    assert Decimal(data["items"][0]["semester_1"]) == Decimal("0.0")
    assert data["items"][0]["semester_2"] is None

    # Phân trang page_size=2 trên tổng 3 học sinh
    page1 = client.get(
        "/api/v1/students",
        params={"school_year_id": seeded_data.year.id, "page": 1, "page_size": 2},
    ).json()
    assert page1["total"] == 3
    assert len(page1["items"]) == 2
    assert page1["page_size"] == 2

    # Giáo viên chỉ thấy lớp 10A1 được phân công (2 học sinh), không thấy 10A2
    login_as(client, TEACHER_USERNAME, TEACHER_PASSWORD)
    teacher_list = client.get(
        "/api/v1/students",
        params={"school_year_id": seeded_data.year.id},
    )
    assert teacher_list.status_code == 200
    assert teacher_list.json()["total"] == 2
    assert {item["code"] for item in teacher_list.json()["items"]} == {
        "HS_A1",
        "HS_A2",
    }

    # Giáo viên cố lọc sang lớp 10A2 không được phân công -> 403
    forbidden = client.get(
        "/api/v1/students",
        params={
            "school_year_id": seeded_data.year.id,
            "classroom_id": seeded_data.class_10a2.id,
        },
    )
    assert forbidden.status_code == 403
