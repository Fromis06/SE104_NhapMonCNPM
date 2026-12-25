"""Entry point FastAPI: lifespan, CORS, X-Request-ID, error handlers và /health."""

import logging
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.deps import DbSession
from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import configure_logging, request_id_var
from app.db.session import get_engine
from app.schemas.common import ErrorDetail, ErrorResponse, HealthResponse

logger = logging.getLogger(__name__)


def _error_json(
    status_code: int,
    code: str,
    message: str,
    details: object = None,
) -> JSONResponse:
    """Đóng gói phản hồi lỗi theo phong bì ErrorResponse thống nhất."""
    body = ErrorResponse(error=ErrorDetail(code=code, message=message, details=details))
    return JSONResponse(status_code=status_code, content=body.model_dump())


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Khởi tạo cấu hình logging khi chạy và đóng pool kết nối khi dừng server."""
    _ = application
    settings = get_settings()
    configure_logging(settings.app_env)
    logger.info("FastAPI server started (env=%s)", settings.app_env)
    yield
    get_engine().dispose()
    logger.info("FastAPI server stopped and DB engine disposed")


def create_app() -> FastAPI:
    """Khởi tạo và lắp ghép đầy đủ ứng dụng FastAPI tách biệt hoàn toàn với client."""
    settings = get_settings()
    application = FastAPI(
        title="Hệ thống Quản lý Học sinh SE104 API",
        version="1.0.0",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "X-CSRF-Token", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
    )

    @application.middleware("http")
    async def request_id_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Gắn X-Request-ID cho mỗi request và đồng bộ vào ContextVar logging."""
        req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        token = request_id_var.set(req_id)
        try:
            response = await call_next(request)
        finally:
            request_id_var.reset(token)
        response.headers["X-Request-ID"] = req_id
        return response

    @application.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        """Ánh xạ ngoại lệ miền AppError sang JSON lỗi chuẩn."""
        _ = request
        return _error_json(exc.status_code, exc.code, exc.message, exc.details)

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Ánh xạ lỗi validate Pydantic 422 sang danh sách lỗi từng trường."""
        _ = request
        field_errors: list[dict[str, str]] = []
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field_errors.append(
                {
                    "field": ".".join(loc) or "request",
                    "message": str(err.get("msg", "Giá trị không hợp lệ.")),
                }
            )
        return _error_json(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "VALIDATION_ERROR",
            "Dữ liệu đầu vào không hợp lệ.",
            details=field_errors,
        )

    @application.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        """Ánh xạ lỗi HTTP mặc định của Starlette/FastAPI về cùng định dạng."""
        _ = request
        message = (
            exc.detail
            if isinstance(exc.detail, str) and exc.detail
            else "Yêu cầu không hợp lệ."
        )
        return _error_json(exc.status_code, f"HTTP_{exc.status_code}", message)

    @application.exception_handler(IntegrityError)
    async def handle_integrity_error(
        request: Request, exc: IntegrityError
    ) -> JSONResponse:
        """Ẩn chi tiết SQL nội bộ khi xảy ra xung đột ràng buộc PostgreSQL."""
        _ = request
        logger.warning("Database integrity conflict: %s", exc.__class__.__name__)
        return _error_json(
            status.HTTP_409_CONFLICT,
            "DATA_CONFLICT",
            "Dữ liệu trùng hoặc đang được sử dụng.",
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        """Ghi đầy đủ traceback ra log nội bộ và trả lỗi 500 an toàn."""
        _ = request
        logger.exception("Unhandled server exception: %s", exc.__class__.__name__)
        return _error_json(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "INTERNAL_SERVER_ERROR",
            "Lỗi nội bộ máy chủ.",
        )

    @application.get(
        "/health",
        response_model=HealthResponse,
        tags=["Health"],
        responses={
            503: {
                "model": HealthResponse,
                "description": "Cơ sở dữ liệu không khả dụng",
            }
        },
    )
    def healthcheck(db: DbSession) -> Response:
        """Kiểm tra trạng thái dịch vụ và kết nối PostgreSQL bằng SELECT 1."""
        try:
            db.execute(text("SELECT 1"))
        except SQLAlchemyError:
            logger.exception("Healthcheck database connection failed")
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content=HealthResponse(
                    status="error", database="unavailable"
                ).model_dump(),
            )
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=HealthResponse(status="ok", database="ok").model_dump(),
        )

    application.include_router(api_v1_router)
    return application


app = create_app()
