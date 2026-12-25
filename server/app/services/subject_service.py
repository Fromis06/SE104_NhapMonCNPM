"""Dịch vụ quản lý danh mục môn học theo QĐ4 và QĐ6 (UC06)."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.subject import Subject
from app.models.user import User
from app.repositories.subject_repository import SubjectRepository
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.services.audit_service import AuditService
from app.services.authz import ensure_manager


class SubjectService:
    """Điều phối tạo mới, đổi tên và ngừng/mở lại môn học (giữ toàn vẹn điểm cũ)."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo SubjectService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._subjects = SubjectRepository(db)
        self._audit = AuditService(db)

    def create(self, payload: SubjectCreate) -> SubjectResponse:
        """Bổ sung môn học mới vào danh mục."""
        ensure_manager(self._actor)
        if self._subjects.get_by_name(payload.name) is not None:
            raise ConflictError(
                "Tên môn học đã tồn tại trong danh mục.",
                code="SUBJECT_ALREADY_EXISTS",
            )
        subject = Subject(name=payload.name, is_active=payload.is_active)
        self._subjects.add(subject)
        self._audit.record(
            self._actor.id,
            "save_subject",
            {
                "subject_id": subject.id,
                "after": SubjectResponse.model_validate(subject).model_dump(),
            },
        )
        self._db.commit()
        return SubjectResponse.model_validate(subject)

    def update(self, subject_id: int, payload: SubjectUpdate) -> SubjectResponse:
        """Đổi tên hoặc bật/tắt trạng thái sử dụng môn học mà không xóa điểm cũ."""
        ensure_manager(self._actor)
        subject = self._subjects.get_for_update(subject_id)
        if subject is None:
            raise NotFoundError(
                "Không tìm thấy môn học.",
                code="SUBJECT_NOT_FOUND",
            )
        duplicate = self._subjects.get_by_name(payload.name)
        if duplicate is not None and duplicate.id != subject.id:
            raise ConflictError(
                "Tên môn học đã tồn tại trong danh mục.",
                code="SUBJECT_ALREADY_EXISTS",
            )

        before = SubjectResponse.model_validate(subject).model_dump()
        subject.name = payload.name
        subject.is_active = payload.is_active
        self._db.flush()
        after = SubjectResponse.model_validate(subject).model_dump()
        self._audit.record(
            self._actor.id,
            "save_subject",
            {"subject_id": subject.id, "before": before, "after": after},
        )
        self._db.commit()
        return SubjectResponse.model_validate(subject)
