"""Regression tests for edge cases in Tithi boundary search."""
from datetime import datetime, timedelta, timezone
import pytest

from app.astronomy.models import GeocentricApparentEclipticLongitudes
from app.calculations.tithi_transitions import next_tithi_boundary

START = datetime(2026, 12, 1, tzinfo=timezone.utc)

class LinearProvider:
    def __init__(self, initial=11.0, rate=0.5):
        self.initial = initial
        self.rate = rate
    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        hours = (instant_utc - START).total_seconds() / 3600
        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc,
            sun_longitude_deg=0.0,
            moon_longitude_deg=(self.initial + self.rate * hours) % 360,
        )

def test_timezone_aware_non_utc_start_is_normalised_to_utc():
    local = START.astimezone(timezone(timedelta(hours=5, minutes=30)))
    result = next_tithi_boundary(LinearProvider(), local)
    assert result.instant_utc.tzinfo == timezone.utc
    assert abs((result.instant_utc - (START + timedelta(hours=2))).total_seconds()) <= 1

def test_start_exactly_on_boundary_returns_following_boundary():
    result = next_tithi_boundary(LinearProvider(initial=12.0), START)
    assert result.from_index == 2
    assert result.to_index == 3
    assert abs((result.instant_utc - (START + timedelta(hours=24))).total_seconds()) <= 1

def test_rejects_naive_start():
    with pytest.raises(ValueError, match="timezone-aware"):
        next_tithi_boundary(LinearProvider(), datetime(2026, 12, 1))

@pytest.mark.parametrize("kwargs", [
    {"scan_step": timedelta(0)},
    {"tolerance": timedelta(0)},
    {"max_search": timedelta(0)},
    {"max_search": timedelta(days=21)},
])
def test_rejects_invalid_search_limits(kwargs):
    with pytest.raises(ValueError):
        next_tithi_boundary(LinearProvider(), START, **kwargs)

def test_rejects_backwards_provider_motion():
    class Backwards:
        def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
            hours = (instant_utc - START).total_seconds() / 3600
            return GeocentricApparentEclipticLongitudes(
                instant_utc=instant_utc, sun_longitude_deg=0.0,
                moon_longitude_deg=(11.0 - hours) % 360,
            )
    with pytest.raises(ValueError, match="moved backwards"):
        next_tithi_boundary(Backwards(), START)
