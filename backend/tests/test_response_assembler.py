from datetime import date,datetime,timedelta,timezone
import pytest
from app.astronomy.models import GeocentricApparentEclipticLongitudes,SunriseDayEvents
from app.calculations.complete_limb_service import calculate_complete_limbs
from app.calculations.response_assembler import assemble_calculation_metadata
from app.calculations.vara import vara_at_sunrise

UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class Fixture:
 def sunrise_day(self,*args): return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
 def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
  h=(instant_utc-START).total_seconds()/3600
  return GeocentricApparentEclipticLongitudes(instant_utc,(100+.1*h)%360,(111+.6*h)%360)

def test_response_assembler_has_stable_contract_and_all_transitions():
 provider=Fixture()
 result=calculate_complete_limbs(provider,local_date=date(2027,1,1),latitude_deg=18.52,
  longitude_deg=73.85,timezone_name="Asia/Kolkata",at_utc=START+timedelta(hours=12),ayanamsha_at=lambda _:24)
 payload=assemble_calculation_metadata(result,vara_at_sunrise(date(2027,1,1),"Asia/Kolkata"),
  local_date=date(2027,1,1),timezone_name="Asia/Kolkata",latitude_deg=18.52,longitude_deg=73.85,
  convention_profile_id="test-only",ayanamsha_name="fixture-only")
 assert payload["contract_version"]=="v1"
 assert payload["udaya"]["tithi_index"]==1
 assert payload["current"]["vara_name"]=="Shukravara"
 assert {x["limb"] for x in payload["transitions"]}=={"tithi","karana","nakshatra","yoga"}
 assert payload["convention"]["status"]=="unapproved_pending_independent_validation"

def test_rejects_mismatched_vara_date():
 provider=Fixture()
 result=calculate_complete_limbs(provider,local_date=date(2027,1,1),latitude_deg=18.52,
  longitude_deg=73.85,timezone_name="Asia/Kolkata",at_utc=START+timedelta(hours=12),ayanamsha_at=lambda _:24)
 with pytest.raises(ValueError,match="Vara date"):
  assemble_calculation_metadata(result,vara_at_sunrise(date(2027,1,2),"Asia/Kolkata"),
   local_date=date(2027,1,1),timezone_name="Asia/Kolkata",latitude_deg=18.52,longitude_deg=73.85,
   convention_profile_id="test-only",ayanamsha_name="fixture-only")
