
"""FastAPI application factory and API error handling."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import Settings, get_settings
from app.core.errors import APIError, error_body


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()

    application = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        description=(
            "Backend API for Indian astronomy, Panchang, "
            "calendrical systems, and IKS knowledge."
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

    @application.exception_handler(APIError)
    async def handle_api_error(
        request: Request,
        exc: APIError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=error_body(
                exc.code,
                exc.message,
                exc.details,
            ),
        )

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:

        # Remove non-JSON-serializable exception objects from errors.
        errors = [
            {
                "loc": error.get("loc"),
                "msg": error.get("msg"),
                "type": error.get("type"),
            }
            for error in exc.errors()
        ]

        # Panchang endpoints use the agreed API error format.
        if request.url.path.startswith(
            f"{app_settings.api_v1_prefix}/panchang"
        ):
            fields = [
                str(error.get("loc", [""])[-1])
                for error in exc.errors()
            ]

            if "date" in fields:
                code = "INVALID_DATE"
                message = "date must use YYYY-MM-DD format."

            elif "timezone" in fields:
                code = "INVALID_TIME_ZONE"
                message = (
                    "The supplied timezone is not a valid IANA timezone."
                )

            elif "latitude" in fields or "longitude" in fields:
                code = "INVALID_COORDINATES"
                message = (
                    "Latitude or longitude is invalid or outside "
                    "the valid range."
                )

            else:
                code = "INVALID_REQUEST"
                message = (
                    "One or more Panchang request parameters are invalid."
                )

            return JSONResponse(
                status_code=400,
                content=error_body(
                    code,
                    message,
                    {"fields": fields},
                ),
            )

        # Other endpoints return standard validation details.
        return JSONResponse(
            status_code=422,
            content={"detail": errors},
        )

    application.include_router(
        api_router,
        prefix=app_settings.api_v1_prefix,
    )

    @application.get(
        "/",
        tags=["root"],
        summary="API welcome",
    )
    def root() -> dict[str, str]:
        return {
            "message": "Welcome to the IKS App API",
            "status": "running",
            "docs": "/docs",
        }

    return application


app = create_app()
