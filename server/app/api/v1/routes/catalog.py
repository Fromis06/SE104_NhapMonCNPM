"""Endpoint lấy danh mục năm học, lớp học, môn học và phân công giảng dạy."""

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, DbSession
from app.schemas.catalog import CatalogResponse
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/catalog", tags=["Catalog"])


@router.get(
    "",
    response_model=CatalogResponse,
    status_code=status.HTTP_200_OK,
)
def get_catalog(db: DbSession, actor: CurrentUser) -> CatalogResponse:
    """Trả danh mục phục vụ giao diện, lọc lớp theo phạm vi người dùng."""
    return CatalogService(db, actor).get_catalog()
