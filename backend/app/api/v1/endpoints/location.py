"""Location validation endpoint."""
from fastapi import APIRouter
from app.schemas.location import LocationInput, LocationResponse
router = APIRouter()

@router.post("/validate", response_model=LocationResponse, summary="Validate a selected location")
def validate_location(location: LocationInput) -> LocationResponse:
    """Validate coordinates and timezone; does not geocode or calculate Panchang."""
    return LocationResponse(**location.model_dump())
