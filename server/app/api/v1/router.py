"""Tổng hợp toàn bộ router của API phiên bản v1 (/api/v1)."""

from fastapi import APIRouter

from app.api.v1.routes import (
    auth,
    catalog,
    students,
)

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth.router)
api_v1_router.include_router(catalog.router)
api_v1_router.include_router(students.router)
