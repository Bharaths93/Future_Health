"""Nawayah FastAPI Main Application."""

from __future__ import annotations

import sys
from contextlib import asynccontextmanager
from pathlib import Path

# Add paths to sys.path to allow both 'app.x' and 'services.api.app.x' imports
current_file = Path(__file__).resolve()
app_dir = current_file.parent
api_dir = app_dir.parent
services_dir = api_dir.parent
project_root = services_dir.parent

for p in [str(api_dir), str(project_root), str(services_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from services.api.app.config import settings
from services.api.app.middleware.audit import AuditMiddleware
from services.api.app.middleware.auth import AuthMiddleware
from services.api.app.middleware.cors import setup_cors
from services.api.app.routers import (
    action_router,
    audit_router,
    coach_router,
    demo_router,
    event_router,
    metrics_router,
    recommendation_router,
    recovery_router,
    state_router,
    user_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager: ensure DB tables and seed action library if needed."""
    try:
        from services.api.app.db.session import init_db
        await init_db()
    except Exception as e:
        # Avoid crashing startup if postgres is not immediately available locally
        pass
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Adaptive behavior change platform backend with JITAI engine and AI coach orchestrator.",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 1. CORS Middleware
setup_cors(app)

# 2. Custom middlewares
app.add_middleware(AuthMiddleware)
app.add_middleware(AuditMiddleware)


# 3. Health check
@app.get("/health", tags=["Health"])
async def health_check():
    """Health status endpoint."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "demo_mode": settings.DEMO_MODE,
        "llm_provider": settings.LLM_PROVIDER,
    }


# 4. Mount all API routers under /api/v1
api_v1_prefix = "/api/v1"
app.include_router(user_router, prefix=api_v1_prefix)
app.include_router(action_router, prefix=api_v1_prefix)
app.include_router(recommendation_router, prefix=api_v1_prefix)
app.include_router(state_router, prefix=api_v1_prefix)
app.include_router(event_router, prefix=api_v1_prefix)
app.include_router(recovery_router, prefix=api_v1_prefix)
app.include_router(metrics_router, prefix=api_v1_prefix)
app.include_router(coach_router, prefix=api_v1_prefix)
app.include_router(demo_router, prefix=api_v1_prefix)
app.include_router(audit_router, prefix=api_v1_prefix)
