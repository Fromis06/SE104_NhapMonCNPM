"""Dịch vụ đọc và cập nhật quy định hiện hành QĐ6 (UC06)."""

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.rule_repository import RuleRepository
from app.schemas.rule import RuleResponse, RuleUpdate
from app.services.audit_service import AuditService
from app.services.authz import ensure_manager


class RuleService:
    """Điều phối đọc và cập nhật quy định với optimistic locking qua version."""

    def __init__(self, db: Session, actor: User) -> None:
        """Khởi tạo RuleService gắn với Session và tài khoản hiện hành."""
        self._db = db
        self._actor = actor
        self._rules = RuleRepository(db)
        self._enrollments = EnrollmentRepository(db)
        self._audit = AuditService(db)

    def get_current(self) -> RuleResponse:
        """Đọc cấu hình quy định hiện hành."""
        rule = self._rules.get_current()
        if rule is None:
            raise NotFoundError(
                "Chưa khởi tạo cấu hình quy định hệ thống.",
                code="RULE_NOT_FOUND",
            )
        return RuleResponse.model_validate(rule)

    def update(self, payload: RuleUpdate) -> RuleResponse:
        """Cập nhật quy định QĐ6, kiểm tra version và không hạ dưới sĩ số hiện tại."""
        ensure_manager(self._actor)
        rule = self._rules.get_for_update()
        if rule is None:
            raise NotFoundError(
                "Chưa khởi tạo cấu hình quy định hệ thống.",
                code="RULE_NOT_FOUND",
            )
        if payload.version != rule.version:
            raise ConflictError(
                "Quy định đã được cập nhật bởi phiên khác, vui lòng tải lại.",
                code="VERSION_CONFLICT",
            )
        largest_class = self._enrollments.max_classroom_size()
        if largest_class > payload.max_size:
            raise ConflictError(
                "Sĩ số tối đa mới nhỏ hơn sĩ số lớp hiện tại.",
                code="MAX_SIZE_BELOW_CURRENT",
            )

        before = RuleResponse.model_validate(rule).model_dump()
        rule.min_age = payload.min_age
        rule.max_age = payload.max_age
        rule.max_size = payload.max_size
        rule.pass_score = payload.pass_score
        rule.version += 1
        self._db.flush()

        after = RuleResponse.model_validate(rule).model_dump()
        self._audit.record(
            self._actor.id,
            "change_rules",
            {"before": before, "after": after},
        )
        self._db.commit()
        return RuleResponse.model_validate(rule)
