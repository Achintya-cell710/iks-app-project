"""Integration tests for tropical Yoga and Karana transition calculations."""
from datetime import date,datetime,timedelta,timezone
from app.astronomy.models import GeocentricApparentEclipticLongitudes,SunriseDayEvents
from app.calculations.limb_service import calculate_extended_limbs
UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class LinearProvider:
    def sunrise_day(self,local_date,latitude_deg,longitude_deg,timezone_name):
        return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
    def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
        hours=(instant_utc-START).total_seconds()/3600
        # Sun 0.1 deg/h, Moon 0.6 deg/h; elongation 0.5 deg/h.
        return GeocentricApparentEclipticLongitudes(instant_utc,(100+0.1*hours)%360,(111+0.6*hours)%360)

def test_yoga_karana_and_tithi_transitions_are_composed():
    result=calculate_extended_limbs(LinearProvider(),local_date=date(2027,1,1),
        latitude_deg=18.52,longitude_deg=73.85,timezone_name="Asia/Kolkata",
        at_utc=START+timedelta(hours=12))
    assert result.current_tithi_index==2
    assert result.current_karana_index==3
    assert result.current_karana_name=="Balava"
    assert result.tropical_yoga_index==17
    assert result.next_tithi_boundary.to_index==3
    assert result.next_karana_boundary.to_index==4
    assert result.next_tropical_yoga_boundary.to_index==18
    assert abs((result.next_karana_boundary.instant_utc-(START+timedelta(hours=14))).total_seconds())<=1
    assert abs((result.next_tropical_yoga_boundary.instant_utc-(START+timedelta(hours=22+8/21))).total_seconds())<=1


def test_rejects_instant_before_requested_sunrise():
    import pytest
    with pytest.raises(ValueError, match="half-open interval"):
        calculate_extended_limbs(LinearProvider(), local_date=date(2027,1,1),
            latitude_deg=18.52, longitude_deg=73.85, timezone_name="Asia/Kolkata",
            at_utc=START-timedelta(seconds=1))


def test_accepts_sunrise_and_rejects_next_sunrise_boundary():
    import pytest
    at_sunrise = calculate_extended_limbs(LinearProvider(), local_date=date(2027,1,1),
        latitude_deg=18.52, longitude_deg=73.85, timezone_name="Asia/Kolkata",
        at_utc=START)
    assert at_sunrise.current_tithi_index == 1
    with pytest.raises(ValueError, match="half-open interval"):
        calculate_extended_limbs(LinearProvider(), local_date=date(2027,1,1),
            latitude_deg=18.52, longitude_deg=73.85, timezone_name="Asia/Kolkata",
            at_utc=START+timedelta(days=1))
