"""FastAPI application factory and root endpoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.api.v1.errors import validation_error_handler

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    app_settings = settings or get_settings()

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        description=(
            "Backend API for exploring Indian astronomy, Panchang, "
            "calendrical systems, and related IKS knowledge."
        ),
    )

    if app_settings.cors_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=app_settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    application.add_exception_handler(RequestValidationError, validation_error_handler)
    application.include_router(api_router, prefix=app_settings.api_v1_prefix)

    @application.get("/", tags=["root"], summary="API welcome")
    def root() -> dict[str, str]:
        return {
            "message": "Welcome to the IKS App API",
            "status": "running",
            "docs": "/docs",
        }

    return application


app = create_app()
