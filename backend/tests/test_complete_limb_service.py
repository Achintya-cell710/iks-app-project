"""Composition tests for the complete Panchang limb calculation layer."""
from datetime import date,datetime,timedelta,timezone
from app.astronomy.models import GeocentricApparentEclipticLongitudes,SunriseDayEvents
from app.calculations.complete_limb_service import calculate_complete_limbs

UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class LinearProvider:
    def sunrise_day(self,local_date,latitude_deg,longitude_deg,timezone_name):
        return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
    def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
        hours=(instant_utc-START).total_seconds()/3600
        return GeocentricApparentEclipticLongitudes(
            instant_utc,(100+0.1*hours)%360,(111+0.6*hours)%360)

def test_composes_all_five_limbs_without_selecting_ayanamsha():
    result=calculate_complete_limbs(LinearProvider(),local_date=date(2027,1,1),
        latitude_deg=18.52,longitude_deg=73.85,timezone_name="Asia/Kolkata",
        at_utc=START+timedelta(hours=12),ayanamsha_at=lambda _:24.0)
    assert result.tropical.current_tithi_index==2
    assert result.tropical.current_karana_name=="Balava"
    assert result.sidereal.ayanamsha_deg==24.0
    assert 1<=result.sidereal.nakshatra_index<=27
    assert 1<=result.sidereal.yoga_index<=27
    assert result.sidereal.next_nakshatra_boundary.to_index in range(1,28)
    assert result.sidereal.next_yoga_boundary.to_index in range(1,28)
    assert result.tropical.next_tithi_boundary.to_index in range(1,31)
    assert result.tropical.next_karana_boundary.to_index in range(1,61)
