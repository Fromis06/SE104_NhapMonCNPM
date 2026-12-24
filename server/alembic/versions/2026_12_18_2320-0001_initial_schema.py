"""Khởi tạo 10 bảng nghiệp vụ chuẩn hóa cho hệ thống Quản lý học sinh SE104.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-18 23:20:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Tạo 10 bảng nghiệp vụ kèm khóa ngoại tổ hợp, ràng buộc CHECK và chỉ mục."""
    op.create_table(
        "rules",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("min_age", sa.Integer(), nullable=False),
        sa.Column("max_age", sa.Integer(), nullable=False),
        sa.Column("max_size", sa.Integer(), nullable=False),
        sa.Column("pass_score", sa.Numeric(4, 2), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.CheckConstraint("id = 1", name="ck_rules_singleton"),
        sa.CheckConstraint("min_age > 0", name="ck_rules_min_age_positive"),
        sa.CheckConstraint("max_age >= min_age", name="ck_rules_age_range_valid"),
        sa.CheckConstraint("max_size > 0", name="ck_rules_max_size_positive"),
        sa.CheckConstraint(
            "pass_score BETWEEN 0 AND 10", name="ck_rules_pass_score_range"
        ),
        sa.CheckConstraint("version >= 1", name="ck_rules_version_positive"),
        sa.PrimaryKeyConstraint("id", name="pk_rules"),
    )

    op.create_table(
        "school_years",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("name", sa.String(length=9), nullable=False),
        sa.Column("admission_date", sa.Date(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_school_years"),
        sa.UniqueConstraint("name", name="uq_school_years_name"),
    )

    op.create_table(
        "students",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("code", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("gender", sa.String(length=10), nullable=False),
        sa.Column("birth_date", sa.Date(), nullable=False),
        sa.Column("address", sa.String(length=300), nullable=False),
        sa.Column("email", sa.String(length=150), nullable=False),
        sa.CheckConstraint(
            "gender IN ('Nam', 'Nữ', 'Khác')", name="ck_students_gender_valid"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_students"),
        sa.UniqueConstraint("code", name="uq_students_code"),
    )

    op.create_table(
        "subjects",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="pk_subjects"),
        sa.UniqueConstraint("name", name="uq_subjects_name"),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("password_hash", sa.String(length=100), nullable=False),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role IN ('manager', 'teacher')", name="ck_users_role_valid"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("username", name="uq_users_username"),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("action", sa.String(length=80), nullable=False),
        sa.Column("detail", sa.String(length=2000), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name="fk_audit_logs_user_id_users"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_audit_logs"),
    )
    op.create_index(
        "ix_audit_logs_created_at_desc",
        "audit_logs",
        [sa.text("created_at DESC")],
        unique=False,
    )

    op.create_table(
        "classrooms",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("school_year_id", sa.BigInteger(), nullable=False),
        sa.Column("name", sa.String(length=20), nullable=False),
        sa.Column("level", sa.Integer(), nullable=False),
        sa.CheckConstraint("level IN (10, 11, 12)", name="ck_classrooms_level_valid"),
        sa.ForeignKeyConstraint(
            ["school_year_id"],
            ["school_years.id"],
            name="fk_classrooms_school_year_id_school_years",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_classrooms"),
        sa.UniqueConstraint(
            "school_year_id", "name", name="uq_classrooms_school_year_id_name"
        ),
        sa.UniqueConstraint(
            "id", "school_year_id", name="uq_classrooms_id_school_year_id"
        ),
    )

    op.create_table(
        "enrollments",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("student_id", sa.BigInteger(), nullable=False),
        sa.Column("school_year_id", sa.BigInteger(), nullable=False),
        sa.Column("classroom_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["student_id"],
            ["students.id"],
            name="fk_enrollments_student_id_students",
        ),
        sa.ForeignKeyConstraint(
            ["classroom_id", "school_year_id"],
            ["classrooms.id", "classrooms.school_year_id"],
            name="fk_enrollments_classroom_school_year",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_enrollments"),
        sa.UniqueConstraint(
            "student_id",
            "school_year_id",
            name="uq_enrollments_student_school_year",
        ),
    )
    op.create_index(
        "ix_enrollments_classroom_id",
        "enrollments",
        ["classroom_id"],
        unique=False,
    )

    op.create_table(
        "teaching_assignments",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("classroom_id", sa.BigInteger(), nullable=False),
        sa.Column("subject_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_teaching_assignments_user_id_users",
        ),
        sa.ForeignKeyConstraint(
            ["classroom_id"],
            ["classrooms.id"],
            name="fk_teaching_assignments_classroom_id_classrooms",
        ),
        sa.ForeignKeyConstraint(
            ["subject_id"],
            ["subjects.id"],
            name="fk_teaching_assignments_subject_id_subjects",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_teaching_assignments"),
        sa.UniqueConstraint(
            "user_id",
            "classroom_id",
            "subject_id",
            name="uq_teaching_assignments_user_classroom_subject",
        ),
    )

    op.create_table(
        "grades",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("enrollment_id", sa.BigInteger(), nullable=False),
        sa.Column("subject_id", sa.BigInteger(), nullable=False),
        sa.Column("semester", sa.Integer(), nullable=False),
        sa.Column("short_score", sa.Numeric(4, 2), nullable=True),
        sa.Column("long_score", sa.Numeric(4, 2), nullable=True),
        sa.CheckConstraint("semester IN (1, 2)", name="ck_grades_semester_valid"),
        sa.CheckConstraint(
            "short_score BETWEEN 0 AND 10", name="ck_grades_short_score_range"
        ),
        sa.CheckConstraint(
            "long_score BETWEEN 0 AND 10", name="ck_grades_long_score_range"
        ),
        sa.ForeignKeyConstraint(
            ["enrollment_id"],
            ["enrollments.id"],
            name="fk_grades_enrollment_id_enrollments",
        ),
        sa.ForeignKeyConstraint(
            ["subject_id"],
            ["subjects.id"],
            name="fk_grades_subject_id_subjects",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_grades"),
        sa.UniqueConstraint(
            "enrollment_id",
            "subject_id",
            "semester",
            name="uq_grades_enrollment_subject_semester",
        ),
    )
    op.create_index(
        "ix_grades_subject_id_semester",
        "grades",
        ["subject_id", "semester"],
        unique=False,
    )


def downgrade() -> None:
    """Gỡ toàn bộ 10 bảng theo thứ tự ngược lại với phụ thuộc khóa ngoại."""
    op.drop_index("ix_grades_subject_id_semester", table_name="grades")
    op.drop_table("grades")
    op.drop_table("teaching_assignments")
    op.drop_index("ix_enrollments_classroom_id", table_name="enrollments")
    op.drop_table("enrollments")
    op.drop_table("classrooms")
    op.drop_index("ix_audit_logs_created_at_desc", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_table("users")
    op.drop_table("subjects")
    op.drop_table("students")
    op.drop_table("school_years")
    op.drop_table("rules")
