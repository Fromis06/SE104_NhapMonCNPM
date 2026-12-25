"""Nhóm endpoint đọc và cập nhật tham số quy định QĐ6 (UC06)."""

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession, ManagerUser
from app.schemas.rule import RuleResponse, RuleUpdate
from app.services.rule_service import RuleService

router = APIRouter(prefix="/rules", tags=["Rules"])


@router.get(
    "",
    response_model=RuleResponse,
    status_code=status.HTTP_200_OK,
)
def get_rules(db: DbSession, actor: CurrentUser) -> RuleResponse:
    """Đọc bộ tham số quy định hiện hành."""
    return RuleService(db, actor).get_current()


@router.put(
    "",
    response_model=RuleResponse,
    status_code=status.HTTP_200_OK,
)
def update_rules(
    payload: RuleUpdate,
    db: DbSession,
    actor: ManagerUser,
) -> RuleResponse:
    """Cập nhật quy định tuổi, sĩ số, điểm đạt kèm kiểm soát version."""
    return RuleService(db, actor).update(payload)
