"""Tests for sunrise-day Tithi assignment and Current/Udaya separation."""
from datetime import datetime, timedelta, timezone
import pytest

from app.astronomy.models import GeocentricApparentEclipticLongitudes, SunriseDayEvents
from app.calculations.sunrise_tithi import assign_sunrise_tithis, tithi_at

UTC = timezone.utc
SUNRISE = datetime(2027, 1, 1, 0, 0, tzinfo=UTC)

class MovingMoonProvider:
    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        hours = (instant_utc - SUNRISE).total_seconds() / 3600
        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc,
            sun_longitude_deg=0.0,
            moon_longitude_deg=(11.0 + hours) % 360.0,
        )

def events(sunrise=SUNRISE, sunset=SUNRISE+timedelta(hours=12), next_sunrise=SUNRISE+timedelta(days=1)):
    return SunriseDayEvents(sunrise, sunset, next_sunrise)

def test_udaya_is_tithi_at_sunrise_not_current_later_in_day():
    provider = MovingMoonProvider()
    result = assign_sunrise_tithis(provider, events())
    assert result.udaya_tithi_index == 1
    assert result.sunset_tithi_index == 2
    assert result.next_sunrise_tithi_index == 3
    assert tithi_at(provider, SUNRISE + timedelta(hours=12)) == 2

def test_rejects_invalid_solar_event_order():
    with pytest.raises(ValueError, match="sunrise < sunset"):
        assign_sunrise_tithis(MovingMoonProvider(), events(sunset=SUNRISE-timedelta(minutes=1)))

def test_rejects_naive_event_instants():
    naive = datetime(2027, 1, 1)
    with pytest.raises(ValueError, match="timezone-aware"):
        assign_sunrise_tithis(MovingMoonProvider(), SunriseDayEvents(naive, naive+timedelta(hours=12), naive+timedelta(days=1)))

def test_rejects_non_utc_event_instants():
    offset = timezone(timedelta(hours=5, minutes=30))
    local = SUNRISE.astimezone(offset)
    with pytest.raises(ValueError, match="UTC"):
        assign_sunrise_tithis(MovingMoonProvider(), SunriseDayEvents(local, local+timedelta(hours=12), local+timedelta(days=1)))
