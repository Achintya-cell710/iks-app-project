"""Smoke tests for the astronomy provider boundary."""
from datetime import datetime, timezone

from app.astronomy.models import (
    GeocentricApparentEclipticLongitudes,
    SunriseDayEvents,
)
from app.astronomy.provider import AstronomyProvider


def test_provider_models_accept_utc_aware_instants() -> None:
    instant = datetime(2026, 12, 18, 6, 0, tzinfo=timezone.utc)
    positions = GeocentricApparentEclipticLongitudes(
        instant_utc=instant,
        sun_longitude_deg=266.0,
        moon_longitude_deg=12.0,
    )
    events = SunriseDayEvents(
        sunrise_utc=instant,
        sunset_utc=datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc),
        next_sunrise_utc=datetime(2026, 12, 19, 6, 0, tzinfo=timezone.utc),
    )

    assert positions.instant_utc is instant
    assert events.sunrise_utc is instant


def test_provider_protocol_is_importable() -> None:
    # Protocol is structural: concrete adapters implement its two methods.
    assert getattr(AstronomyProvider, "_is_protocol", False)
