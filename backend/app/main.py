"""FastAPI application factory and shared API error handling."""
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
        description="Backend API for Indian astronomy, Panchang, calendrical systems, and IKS knowledge.",
    )
    application.state.settings = app_settings
    if app_settings.cors_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=app_settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    @application.exception_handler(APIError)
    async def handle_api_error(request: Request, exc: APIError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content=error_body(exc.code, exc.message, exc.details))

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            {"loc": list(error.get("loc", ())), "msg": error.get("msg"), "type": error.get("type")}
            for error in exc.errors()
        ]
        fields = [str(error.get("loc", [""])[-1]) for error in exc.errors()]
        if "latitude" in fields:
            code, message = "INVALID_LATITUDE", "latitude must be between -90 and 90."
        elif "longitude" in fields:
            code, message = "INVALID_LONGITUDE", "longitude must be between -180 and 180."
        elif "timezone" in fields:
            code, message = "INVALID_TIME_ZONE", "timezone must be a valid IANA timezone identifier."
        elif "date" in fields:
            code, message = "INVALID_DATE", "date must use YYYY-MM-DD format."
        elif "at" in fields:
            code, message = "INVALID_TIMESTAMP", "at is required and must be an ISO-8601 timestamp with an explicit UTC offset."
        else:
            code, message = "INVALID_REQUEST", "One or more request fields are invalid."
        return JSONResponse(
            status_code=400,
            content=error_body(code, message, {"fields": fields, "validation_errors": errors}),
        )

    application.include_router(api_router, prefix=app_settings.api_v1_prefix)

    @application.get("/", tags=["root"], summary="API welcome")
    def root() -> dict[str, str]:
        return {"message": "Welcome to the IKS App API", "status": "running", "docs": "/docs"}

    return application


app = create_app()
