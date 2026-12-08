"""FastAPI application factory and composition root."""

from __future__ import annotations

import logging

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from server.config.config import settings
from server.config.db.database import get_db
from server.exception import (
    ServiceUnavailableError,
    register_error_handlers,
)
from server.middleware import add_request_context
from server.routes.category import router as category_router
from server.routes.product import router as product_router

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        A fully wired application with middleware, error handlers, and routes.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        description="A FastAPI + PostgreSQL product management system",
        version="1.0.0",
        debug=settings.DEBUG,
    )

    add_request_context(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)

    app.include_router(product_router, prefix=settings.API_V1_STR)
    app.include_router(category_router, prefix=settings.API_V1_STR)

    @app.get("/health", tags=["health"], summary="Health check")
    def health(db: Session = Depends(get_db)) -> dict[str, str]:
        """Verify the API process and database connection are healthy."""
        try:
            db.execute(text("SELECT 1"))
        except Exception as exc:  # pragma: no cover - depends on live DB
            logger.exception("Health check failed")
            raise ServiceUnavailableError("Database is unavailable") from exc
        return {"status": "ok"}

    @app.get("/", tags=["root"], summary="API root")
    async def root() -> dict[str, str]:
        """Return a friendly welcome message."""
        return {"message": "Welcome to the Product Management API"}

    return app


app = create_app()
