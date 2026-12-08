"""Reusable FastAPI dependencies."""

from fastapi import Header

from server.config.config import settings
from server.exception import UnauthorizedError


async def require_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    """Require an API key on write endpoints when one is configured.

    Args:
        x_api_key: Value of the ``X-API-Key`` request header, if present.

    Raises:
        UnauthorizedError: When ``API_KEY`` is set and the header does not
            match it.
    """
    if settings.API_KEY and x_api_key != settings.API_KEY:
        raise UnauthorizedError("Invalid or missing API key")
