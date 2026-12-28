"""Tests for explicit ayanamsha injection into sidereal limbs."""
from datetime import datetime, timedelta, timezone
import pytest
from app.astronomy.models import GeocentricApparentEclipticLongitudes
from app.calculations.sidereal_limb_service import calculate_sidereal_limbs

UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class LinearProvider:
    def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
        hours=(instant_utc-START).total_seconds()/3600
        return GeocentricApparentEclipticLongitudes(
            instant_utc,(100+0.1*hours)%360,(111+0.6*hours)%360)

def test_sidereal_limbs_use_same_injected_ayanamsha_for_sun_and_moon():
    result=calculate_sidereal_limbs(LinearProvider(),START+timedelta(hours=12),lambda _:24.0)
    assert result.ayanamsha_deg==24.0
    assert result.nakshatra_index==8
    assert result.yoga_index==13
    assert result.next_nakshatra_boundary.to_index==9
    assert result.next_yoga_boundary.to_index==14

def test_non_finite_ayanamsha_is_rejected():
    with pytest.raises(ValueError,match="finite"):
        calculate_sidereal_limbs(LinearProvider(),START,lambda _:float("nan"))

def test_naive_instant_is_rejected():
    with pytest.raises(ValueError,match="timezone-aware"):
        calculate_sidereal_limbs(LinearProvider(),datetime(2027,1,1),lambda _:24.0)


def test_non_utc_instant_is_normalized_before_provider_calls():
    local = START.astimezone(timezone(timedelta(hours=5, minutes=30)))

    class UtcOnlyProvider:
        def apparent_geocentric_ecliptic_longitudes(self, instant_utc):
            assert instant_utc.utcoffset() == timedelta(0)
            return LinearProvider().apparent_geocentric_ecliptic_longitudes(instant_utc)

    result = calculate_sidereal_limbs(UtcOnlyProvider(), local, lambda _: 24.0)
    assert result.ayanamsha_deg == 24.0
    assert result.nakshatra_index == 8
