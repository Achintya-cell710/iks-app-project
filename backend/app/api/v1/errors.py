"""Shared v1 API error envelope helpers."""
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

def error_response(status_code: int, code: str, message: str, details: dict | None = None) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"error": {
        "code": code, "message": message, "details": details or {}
    }})

async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    errors = []
    for item in exc.errors():
        loc = [str(part) for part in item.get("loc", []) if part != "query"]
        errors.append({"field": ".".join(loc), "message": item.get("msg", "Invalid value")})
    first = errors[0] if errors else {"field": "request", "message": "Invalid request"}
    code_by_field = {
        "date": "INVALID_DATE", "latitude": "INVALID_LATITUDE",
        "longitude": "INVALID_LONGITUDE", "timezone": "INVALID_TIME_ZONE",
        "at": "INVALID_TIMESTAMP", "profile_id": "UNKNOWN_PROFILE",
    }
    code = code_by_field.get(first["field"], "INVALID_REQUEST")
    return error_response(400, code, "Request validation failed.", {"fields": errors})
