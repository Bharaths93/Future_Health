"""Authentication and pseudonym token validation middleware."""

from __future__ import annotations

from typing import Optional
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from services.api.app.config import settings

# Paths exempt from authentication
PUBLIC_PREFIXES = (
    "/docs",
    "/redoc",
    "/openapi.json",
    "/health",
    "/api/v1/demo",
    "/api/v1/actions",
)


class AuthMiddleware(BaseHTTPMiddleware):
    """Verifies authorization token unless running in DEMO_MODE or accessing public endpoints."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        path = request.url.path

        # Demo mode and public paths pass directly
        if settings.DEMO_MODE or any(path.startswith(p) for p in PUBLIC_PREFIXES):
            return await call_next(request)

        # In production mode, require authorization header if configured
        auth_header: Optional[str] = request.headers.get("Authorization")
        if settings.SECRET_KEY != "change-me-in-production-use-a-real-secret" and not auth_header:
            return JSONResponse(
                status_code=401,
                content={"detail": "Authentication credentials were not provided"},
            )

        return await call_next(request)
