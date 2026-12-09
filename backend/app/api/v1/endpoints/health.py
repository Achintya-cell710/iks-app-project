"""Health-check endpoint."""

from fastapi import APIRouter
from pydantic import BaseModel


router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    service: str


@router.get("", response_model=HealthResponse, summary="Check API health")
def health_check() -> HealthResponse:
    """Return a lightweight health status for monitoring and local checks."""
    return HealthResponse(status="healthy", service="iks-app-backend")
