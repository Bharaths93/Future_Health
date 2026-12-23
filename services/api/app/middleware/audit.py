"""Request audit and timing middleware."""

from __future__ import annotations

import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger("nawayah.audit")


class AuditMiddleware(BaseHTTPMiddleware):
    """Logs incoming request execution time and path for compliance auditing."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()
        response = await call_next(request)
        duration = round((time.perf_counter() - start_time) * 1000, 2)

        # Record header for observability
        response.headers["X-Process-Time-Ms"] = str(duration)

        # Log sensitive endpoints access
        path = request.url.path
        if any(p in path for p in ["/consents", "/events", "/recovery", "/coach"]):
            logger.info(
                f"[AUDIT] {request.method} {path} - Status: {response.status_code} - Latency: {duration}ms"
            )

        return response
