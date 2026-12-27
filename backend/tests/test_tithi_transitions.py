"""Tests for provider-backed Tithi transition search."""
from datetime import datetime, timedelta, timezone

from app.astronomy.models import GeocentricApparentEclipticLongitudes
from app.calculations.tithi_transitions import next_tithi_boundary

class LinearProvider:
    def __init__(self, start, rate_deg_per_hour=0.5, initial=11.0):
        self.start = start
        self.rate = rate_deg_per_hour
        self.initial = initial

    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        hours = (instant_utc - self.start).total_seconds() / 3600
        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc,
            sun_longitude_deg=0.0,
            moon_longitude_deg=(self.initial + self.rate * hours) % 360,
        )

def test_finds_next_tithi_boundary_within_one_second():
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    provider = LinearProvider(start)
    result = next_tithi_boundary(provider, start)
    expected = start + timedelta(hours=2)
    assert abs((result.instant_utc - expected).total_seconds()) <= 1
    assert result.from_index == 1
    assert result.to_index == 2

def test_finds_boundary_across_zero_degree_wrap():
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    provider = LinearProvider(start, initial=359.0)
    result = next_tithi_boundary(provider, start)
    expected = start + timedelta(hours=2)
    assert abs((result.instant_utc - expected).total_seconds()) <= 1
    assert result.from_index == 30
    assert result.to_index == 1
