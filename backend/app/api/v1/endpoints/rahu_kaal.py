"""Location-aware Rahu Kaal preview endpoint."""
from datetime import date

from fastapi import APIRouter, Query

from app.api.v1.errors import error_response
from app.astronomy.factory import get_astronomy_provider
from app.calculations.rahu_kaal_service import calculate_location_rahu_kaal
from app.locations.rahu_kaal_pilot import PUNE_LOCATION

router = APIRouter()


@router.get("/rahu-kaal", summary="Preview Rahu Kaal for a selected location")
def location_rahu_kaal(
    date: date = Query(...),
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    timezone_name: str = Query(..., alias="timezone"),
    city: str = Query("Selected location", min_length=1, max_length=100),
    region: str | None = Query(None, max_length=100),
    country: str = Query("India", min_length=1, max_length=100),
):
    provider = get_astronomy_provider()
    if provider is None:
        return error_response(503, "ASTRONOMY_PROVIDER_UNAVAILABLE",
            "Rahu Kaal cannot be calculated because the local astronomy provider is unavailable.")
    try:
        return calculate_location_rahu_kaal(
            provider, date, city=city, region=region, country=country,
            latitude=latitude, longitude=longitude, timezone_name=timezone_name,
        )
    except (ValueError, OSError, RuntimeError) as exc:
        return error_response(503, "RAHU_KAAL_UNAVAILABLE",
            "Rahu Kaal could not be calculated for this location and date.", {"reason": str(exc)})


@router.get("/rahu-kaal/pune", summary="Preview Rahu Kaal for Pune (legacy alias)")
def pune_rahu_kaal(date: date = Query(...)):
    return location_rahu_kaal(
        date=date, latitude=PUNE_LOCATION["latitude"], longitude=PUNE_LOCATION["longitude"],
        timezone_name=PUNE_LOCATION["timezone"], city=PUNE_LOCATION["city"],
        region=PUNE_LOCATION["region"], country=PUNE_LOCATION["country"],
    )
