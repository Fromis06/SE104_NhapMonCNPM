"""Tập hợp toàn bộ ORM models để Alembic autogenerate nhận diện đầy đủ."""

from app.db.base import Base
from app.models.audit_log import AuditLog
from app.models.classroom import Classroom
from app.models.enrollment import Enrollment
from app.models.grade import Grade
from app.models.rule import Rule
from app.models.school_year import SchoolYear
from app.models.student import Student
from app.models.subject import Subject
from app.models.teaching_assignment import TeachingAssignment
from app.models.user import User

__all__ = [
    "AuditLog",
    "Base",
    "Classroom",
    "Enrollment",
    "Grade",
    "Rule",
    "SchoolYear",
    "Student",
    "Subject",
    "TeachingAssignment",
    "User",
]
