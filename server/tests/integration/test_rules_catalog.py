"""Integration test cho UC06 (QĐ6: Quy định, Lớp học, Môn học và Optimistic Lock)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Enrollment, Grade, Student
from tests.conftest import (
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    SeededContext,
    login_as,
)

pytestmark = pytest.mark.integration


def test_rules_optimistic_lock_max_size_guard_and_age_effect(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)

    # Xếp 2 học sinh vào 10A1 để kiểm tra chốt chặn hạ max_size < 2
    for idx in (1, 2):
        student = Student(
            code=f"HS_Q{idx}",
            name=f"Học sinh Q{idx}",
            gender="Nữ",
            birth_date=date(2010, 6, idx),
            address="TP.HCM",
            email=f"q{idx}@thpt.edu.vn",
        )
        db_session.add(student)
        db_session.flush()
        db_session.add(
            Enrollment(
                student_id=student.id,
                school_year_id=seeded_data.year.id,
                classroom_id=seeded_data.class_10a1.id,
            )
        )
    db_session.commit()

    # Hạ max_size xuống 1 khi 10A1 đang có 2 học sinh -> 409 Conflict
    lower_size = client.put(
        "/api/v1/rules",
        json={
            "min_age": 15,
            "max_age": 20,
            "max_size": 1,
            "pass_score": "5.00",
            "version": 1,
        },
    )
    assert lower_size.status_code == 409
    assert lower_size.json()["error"]["code"] == "MAX_SIZE_BELOW_CURRENT"

    # min_age > max_age -> 422 Validation Error
    bad_range = client.put(
        "/api/v1/rules",
        json={
            "min_age": 22,
            "max_age": 18,
            "max_size": 40,
            "pass_score": "5.00",
            "version": 1,
        },
    )
    assert bad_range.status_code == 422

    # Cập nhật hợp lệ (nới tuổi lên 14..21) -> version tăng lên 2
    ok = client.put(
        "/api/v1/rules",
        json={
            "min_age": 14,
            "max_age": 21,
            "max_size": 35,
            "pass_score": "5.50",
            "version": 1,
        },
    )
    assert ok.status_code == 200
    assert ok.json()["version"] == 2

    # Gửi lại version cũ (1) -> 409 Conflict
    stale = client.put(
        "/api/v1/rules",
        json={
            "min_age": 15,
            "max_age": 20,
            "max_size": 40,
            "pass_score": "5.00",
            "version": 1,
        },
    )
    assert stale.status_code == 409
    assert stale.json()["error"]["code"] == "VERSION_CONFLICT"

    # Quy định tuổi mới (14..21) có hiệu lực ngay cho lần tiếp nhận tiếp theo
    admit_14 = client.post(
        "/api/v1/students",
        json={
            "code": "HS_NEW14",
            "name": "Trần Tuổi 14",
            "gender": "Nam",
            "birth_date": "2012-09-01",
            "address": "TP.HCM",
            "email": "new14@thpt.edu.vn",
            "school_year_id": seeded_data.year.id,
        },
    )
    assert admit_14.status_code == 201


def test_classrooms_crud_and_delete_protections(
    client: TestClient,
    seeded_data: SeededContext,
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)

    # Tạo lớp mới 12A1 -> 201 Created
    created = client.post(
        "/api/v1/classes",
        json={
            "school_year_id": seeded_data.year.id,
            "name": "12A1",
            "level": 12,
        },
    )
    assert created.status_code == 201
    classroom_id = created.json()["id"]

    # Đổi tên hợp lệ -> 200 OK
    renamed = client.put(
        f"/api/v1/classes/{classroom_id}",
        json={
            "school_year_id": seeded_data.year.id,
            "name": "12A2",
            "level": 12,
        },
    )
    assert renamed.status_code == 200
    assert renamed.json()["name"] == "12A2"

    # Cố đổi khối (12 -> 11) -> 400 Bad Request
    change_level = client.put(
        f"/api/v1/classes/{classroom_id}",
        json={
            "school_year_id": seeded_data.year.id,
            "name": "12A2",
            "level": 11,
        },
    )
    assert change_level.status_code == 400
    assert change_level.json()["error"]["code"] == "CLASSROOM_IMMUTABLE_SCOPE"

    # Xóa lớp rỗng 12A2 -> 200 OK
    deleted = client.delete(f"/api/v1/classes/{classroom_id}")
    assert deleted.status_code == 200

    # Lớp 10A1 đang có phân công giảng dạy -> chặn xóa 409 Conflict
    blocked = client.delete(f"/api/v1/classes/{seeded_data.class_10a1.id}")
    assert blocked.status_code == 409
    assert blocked.json()["error"]["code"] == "CLASS_IN_USE"


def test_subjects_crud_preserves_grades_on_disable_and_reenable(
    client: TestClient,
    db_session: Session,
    seeded_data: SeededContext,
):
    student = Student(
        code="HS_SUB1",
        name="Học sinh Môn học",
        gender="Nữ",
        birth_date=date(2010, 8, 10),
        address="TP.HCM",
        email="sub1@thpt.edu.vn",
    )
    db_session.add(student)
    db_session.flush()
    enrollment = Enrollment(
        student_id=student.id,
        school_year_id=seeded_data.year.id,
        classroom_id=seeded_data.class_10a1.id,
    )
    db_session.add(enrollment)
    db_session.flush()
    grade = Grade(
        enrollment_id=enrollment.id,
        subject_id=seeded_data.subject_physics.id,
        semester=1,
    )
    grade.replace_scores(Decimal("8.0"), Decimal("8.0"))
    db_session.add(grade)
    db_session.commit()

    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)

    # Tạo môn mới và chặn trùng tên
    created = client.post(
        "/api/v1/subjects",
        json={"name": "Tin học", "is_active": True},
    )
    assert created.status_code == 201
    dup = client.post(
        "/api/v1/subjects",
        json={"name": "Tin học", "is_active": True},
    )
    assert dup.status_code == 409

    # Ngừng môn Lý -> điểm cũ vẫn còn trong bảng điểm, mở lại thì nhập điểm được
    disable = client.put(
        f"/api/v1/subjects/{seeded_data.subject_physics.id}",
        json={"name": "Vật Lý", "is_active": False},
    )
    assert disable.status_code == 200
    assert disable.json()["is_active"] is False

    kept = client.get(
        "/api/v1/grades",
        params={
            "classroom_id": seeded_data.class_10a1.id,
            "subject_id": seeded_data.subject_physics.id,
            "semester": 1,
        },
    )
    assert kept.status_code == 200
    assert Decimal(kept.json()[0]["average"]) == Decimal("8.0")

    reenable = client.put(
        f"/api/v1/subjects/{seeded_data.subject_physics.id}",
        json={"name": "Vật Lý", "is_active": True},
    )
    assert reenable.status_code == 200
    assert reenable.json()["is_active"] is True
