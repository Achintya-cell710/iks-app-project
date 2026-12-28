"""End-to-end service tests using deterministic injected astronomy fixtures."""
from datetime import date, datetime, timedelta, timezone
import pytest

from app.astronomy.models import GeocentricApparentEclipticLongitudes, SunriseDayEvents
from app.calculations.panchang_service import PanchangCalculationService

UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)

class LinearFixtureProvider:
    def sunrise_day(self, local_date, latitude_deg, longitude_deg, timezone_name):
        assert local_date == date(2027,1,1)
        assert timezone_name == "Asia/Kolkata"
        return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
    def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
        hours=(instant_utc-START).total_seconds()/3600
        # Relative elongation advances at 0.5 degrees/hour.
        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc,
            sun_longitude_deg=100.0,
            moon_longitude_deg=(111.0+0.5*hours)%360.0,
        )

def test_service_integrates_current_udaya_karana_and_transition():
    result=PanchangCalculationService(LinearFixtureProvider()).calculate_tithi(
        local_date=date(2027,1,1),latitude_deg=18.52,longitude_deg=73.85,
        timezone_name="Asia/Kolkata",at_utc=START+timedelta(hours=12))
    assert result.udaya_tithi_index == 1
    assert result.current_tithi_index == 2
    assert result.sunset_tithi_index == 2
    assert result.next_sunrise_tithi_index == 2
    assert result.current_karana_index == 3
    assert result.current_karana_name == "Balava"
    assert abs((result.next_tithi_boundary.instant_utc-(START+timedelta(hours=26))).total_seconds()) <= 1

def test_service_rejects_naive_instant():
    with pytest.raises(ValueError,match="timezone-aware"):
        PanchangCalculationService(LinearFixtureProvider()).calculate_tithi(
            local_date=date(2027,1,1),latitude_deg=18.52,longitude_deg=73.85,
            timezone_name="Asia/Kolkata",at_utc=datetime(2027,1,1))


def test_service_rejects_instant_outside_sunrise_day():
    with pytest.raises(ValueError, match="half-open interval"):
        PanchangCalculationService(LinearFixtureProvider()).calculate_tithi(
            local_date=date(2027,1,1),latitude_deg=18.52,longitude_deg=73.85,
            timezone_name="Asia/Kolkata",at_utc=START-timedelta(seconds=1))
