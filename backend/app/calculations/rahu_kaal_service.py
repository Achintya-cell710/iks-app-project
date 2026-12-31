"""Location-independent Rahu Kaal service using local solar events."""
from datetime import date

from app.astronomy.provider import AstronomyProvider
from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal


def calculate_location_rahu_kaal(
    provider: AstronomyProvider, local_date: date, *, city: str,
    region: str | None, country: str, latitude: float, longitude: float,
    timezone_name: str,
) -> dict[str, object]:
    """Calculate Rahu Kaal from the selected location's own sunrise and sunset."""
    if not -90 <= latitude <= 90:
        raise ValueError("latitude must be between -90 and 90 degrees")
    if not -180 <= longitude <= 180:
        raise ValueError("longitude must be between -180 and 180 degrees")
    solar = provider.sunrise_day(local_date, latitude, longitude, timezone_name)
    result = calculate_rahu_kaal(local_date, solar.sunrise_utc, solar.sunset_utc, timezone_name)
    payload = serialize_rahu_kaal(result)
    payload.update({
        "location": {"city": city, "region": region, "country": country,
                     "latitude": latitude, "longitude": longitude},
        "calculation": "local_astronomy_provider_plus_weekday_eighths",
    })
    return payload


def calculate_pune_rahu_kaal(provider: AstronomyProvider, local_date: date) -> dict[str, object]:
    """Backward-compatible Pune service."""
    from app.locations.rahu_kaal_pilot import PUNE_LOCATION
    return calculate_location_rahu_kaal(
        provider, local_date, city=PUNE_LOCATION["city"], region=PUNE_LOCATION["region"],
        country=PUNE_LOCATION["country"], latitude=PUNE_LOCATION["latitude"],
        longitude=PUNE_LOCATION["longitude"], timezone_name=PUNE_LOCATION["timezone"],
    )
