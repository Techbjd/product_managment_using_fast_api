"""Domain errors and the single place they become HTTP responses."""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base class for expected, client-facing errors."""

    status_code: int = 400
    code: str = "bad_request"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class NotFoundError(AppError):
    """Requested resource does not exist (HTTP 404)."""

    status_code = 404
    code = "not_found"


class ConflictError(AppError):
    """Request conflicts with current state (HTTP 409)."""

    status_code = 409
    code = "conflict"


class UnauthorizedError(AppError):
    """Missing or invalid credentials (HTTP 401)."""

    status_code = 401
    code = "unauthorized"


class ServiceUnavailableError(AppError):
    """A required dependency is unavailable (HTTP 503)."""

    status_code = 503
    code = "unavailable"


class ProductNotFound(NotFoundError):
    """Raised when a product id cannot be found."""

    def __init__(self, product_id: int) -> None:
        self.product_id = product_id
        super().__init__(f"Product with id {product_id} was not found")


class CategoryNotFound(NotFoundError):
    """Raised when a category id cannot be found."""

    def __init__(self, category_id: int) -> None:
        self.category_id = category_id
        super().__init__(f"Category with id {category_id} was not found")


class SubcategoryNotFound(NotFoundError):
    """Raised when a subcategory id cannot be found."""

    def __init__(self, subcategory_id: int) -> None:
        self.subcategory_id = subcategory_id
        super().__init__(f"Subcategory with id {subcategory_id} was not found")


class DuplicateError(ConflictError):
    """Raised when a unique value already exists."""

    def __init__(self, message: str) -> None:
        super().__init__(message)


def _error_response(status_code: int, code: str, message: str) -> JSONResponse:
    """Build the single error envelope used by every endpoint."""
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def register_error_handlers(app: FastAPI) -> None:
    """Attach the project-wide exception handlers to ``app``.

    Args:
        app: The FastAPI application to configure.
    """

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return _error_response(exc.status_code, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "loc": list(error.get("loc", [])),
                "msg": str(error.get("msg", "")),
                "type": str(error.get("type", "")),
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Invalid request",
                    "details": details,
                }
            },
        )

    @app.exception_handler(IntegrityError)
    async def handle_integrity_error(
        request: Request, exc: IntegrityError
    ) -> JSONResponse:
        logger.warning("Database integrity error: %s", exc)
        return _error_response(409, "conflict", "The request conflicts with existing data")

    @app.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request, exc: Exception
    ) -> JSONResponse:
        logger.exception(
            "Unhandled error method=%s path=%s", request.method, request.url.path
        )
        return _error_response(500, "internal", "Internal error")
