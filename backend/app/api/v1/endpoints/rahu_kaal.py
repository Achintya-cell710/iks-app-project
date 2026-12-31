"""Pune-only Rahu Kaal pilot endpoint; explicitly preview-only."""
from datetime import date

from fastapi import APIRouter, Query

from app.api.v1.errors import error_response
from app.astronomy.factory import get_astronomy_provider
from app.calculations.rahu_kaal_service import calculate_pune_rahu_kaal

router = APIRouter()


@router.get("/rahu-kaal/pune", summary="Preview Rahu Kaal for Pune only")
def pune_rahu_kaal(date: date = Query(...)):
    """Calculate Pune Rahu Kaal from the configured local astronomy provider."""
    provider = get_astronomy_provider()
    if provider is None:
        return error_response(
            503,
            "ASTRONOMY_PROVIDER_UNAVAILABLE",
            "Pune Rahu Kaal cannot be calculated because the verified local astronomy provider is unavailable.",
        )
    try:
        return calculate_pune_rahu_kaal(provider, date)
    except (ValueError, OSError, RuntimeError) as exc:
        return error_response(
            503,
            "RAHU_KAAL_UNAVAILABLE",
            "Pune Rahu Kaal could not be calculated for this date.",
            {"reason": str(exc)},
        )
