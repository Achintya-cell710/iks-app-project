"""Pune-only Rahu Kaal pilot service using the configured astronomy provider."""
from datetime import date

from app.astronomy.provider import AstronomyProvider
from app.calculations.rahu_kaal import calculate_rahu_kaal, serialize_rahu_kaal
from app.locations.rahu_kaal_pilot import PUNE_LOCATION


def calculate_pune_rahu_kaal(provider: AstronomyProvider, local_date: date) -> dict[str, object]:
    """Calculate Pune Rahu Kaal from this date's locally calculated solar events."""
    solar = provider.sunrise_day(
        local_date,
        PUNE_LOCATION["latitude"],
        PUNE_LOCATION["longitude"],
        PUNE_LOCATION["timezone"],
    )
    result = calculate_rahu_kaal(
        local_date, solar.sunrise_utc, solar.sunset_utc, PUNE_LOCATION["timezone"]
    )
    payload = serialize_rahu_kaal(result)
    payload.update({
        "location": {
            "city": PUNE_LOCATION["city"],
            "region": PUNE_LOCATION["region"],
            "country": PUNE_LOCATION["country"],
            "latitude": PUNE_LOCATION["latitude"],
            "longitude": PUNE_LOCATION["longitude"],
        },
        "calculation": "local_astronomy_provider_plus_weekday_eighths",
    })
    return payload
