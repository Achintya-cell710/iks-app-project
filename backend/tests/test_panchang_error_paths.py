"""Error-path tests for the Panchang v1 API and preview safety gates."""
from datetime import datetime,timedelta,timezone
from fastapi.testclient import TestClient
from app.astronomy.models import GeocentricApparentEclipticLongitudes,SunriseDayEvents
from app.core.config import Settings
from app.main import create_app

BASE="/api/v1/panchang"
VALID={"date":"2027-01-01","latitude":18.52,"longitude":73.85,
 "timezone":"Asia/Kolkata","at":"2027-01-01T17:30:00+05:30","ayanamsha_deg":24}
UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class FixtureProvider:
 def sunrise_day(self,*args): return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
 def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
  h=(instant_utc-START).total_seconds()/3600
  return GeocentricApparentEclipticLongitudes(instant_utc,(100+.1*h)%360,(111+.6*h)%360)

def preview_client(monkeypatch,provider=None):
 from app.astronomy import factory
 monkeypatch.setattr(factory,"get_astronomy_provider",lambda:provider)
 monkeypatch.setattr("app.core.config.get_settings",lambda:Settings(panchang_preview_enabled=True))
 return TestClient(create_app(Settings()))

def test_preview_rejects_invalid_timezone(monkeypatch):
 r=preview_client(monkeypatch,FixtureProvider()).get(BASE+"/preview",params={**VALID,"timezone":"Mars/Olympus"})
 assert r.status_code==400
 assert r.json()["error"]["code"]=="INVALID_TIME_ZONE"

def test_preview_rejects_timezone_offset_mismatch(monkeypatch):
 r=preview_client(monkeypatch,FixtureProvider()).get(BASE+"/preview",params={**VALID,"at":"2027-01-01T17:30:00Z"})
 assert r.status_code==400
 assert r.json()["error"]["code"]=="TIMESTAMP_OFFSET_MISMATCH"

def test_preview_returns_503_without_provider(monkeypatch):
 r=preview_client(monkeypatch,None).get(BASE+"/preview",params=VALID)
 assert r.status_code==503
 assert r.json()["error"]["code"]=="ASTRONOMY_PROVIDER_UNAVAILABLE"

def test_preview_rejects_out_of_range_coordinates(monkeypatch):
 r=preview_client(monkeypatch,FixtureProvider()).get(BASE+"/preview",params={**VALID,"latitude":91})
 assert r.status_code==400
 assert r.json()["error"]["code"]=="INVALID_LATITUDE"

def test_production_endpoint_remains_closed_even_with_preview_enabled(monkeypatch):
 monkeypatch.setattr("app.core.config.get_settings",lambda:Settings(panchang_preview_enabled=True))
 r=TestClient(create_app(Settings())).get(BASE,params={k:v for k,v in VALID.items() if k!="ayanamsha_deg"})
 assert r.status_code==409
 assert r.json()["error"]["code"]=="CONVENTION_NOT_APPROVED"

def test_unknown_production_profile_is_not_silently_selected():
 r=TestClient(create_app(Settings())).get(BASE,params={**{k:v for k,v in VALID.items() if k!="ayanamsha_deg"},"profile_id":"made-up"})
 assert r.status_code==404
 assert r.json()["error"]["code"]=="UNKNOWN_PROFILE"


def test_preview_rejects_timestamp_outside_sunrise_day(monkeypatch):
    params = {**VALID, "at": "2027-01-01T05:00:00+05:30"}
    r = preview_client(monkeypatch, FixtureProvider()).get(BASE+"/preview", params=params)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "TIMESTAMP_OUTSIDE_PANCHANG_DAY"
