"""CORS configuration middleware helper."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.api.app.config import settings


def setup_cors(app: FastAPI) -> None:
    """Register Cross-Origin Resource Sharing middleware."""
    origins = settings.API_CORS_ORIGINS
    if isinstance(origins, str):
        origins = [origins]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins if origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
