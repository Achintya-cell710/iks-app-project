"""Location validation endpoint."""

from fastapi import APIRouter

from app.schemas.location import LocationInput, LocationResponse


router = APIRouter()


@router.post(
    "/validate",
    response_model=LocationResponse,
    summary="Validate a selected location",
)
def validate_location(location: LocationInput) -> LocationResponse:
    """Validate coordinates and timezone before location-aware calculations.

    This endpoint does not perform geocoding, sunrise/sunset calculations,
    or Panchang/Hora calculations.
    """
    return LocationResponse(**location.model_dump())
