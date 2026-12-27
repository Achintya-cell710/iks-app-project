"""API integration tests for the explicitly non-production Panchang preview."""
from datetime import datetime,timedelta,timezone
from fastapi.testclient import TestClient
from app.astronomy.models import GeocentricApparentEclipticLongitudes,SunriseDayEvents
from app.core.config import Settings
from app.main import create_app

UTC=timezone.utc
START=datetime(2027,1,1,tzinfo=UTC)
class FixtureProvider:
 def sunrise_day(self,local_date,latitude_deg,longitude_deg,timezone_name):
  return SunriseDayEvents(START,START+timedelta(hours=12),START+timedelta(days=1))
 def apparent_geocentric_ecliptic_longitudes(self,instant_utc):
  h=(instant_utc-START).total_seconds()/3600
  return GeocentricApparentEclipticLongitudes(instant_utc,(100+.1*h)%360,(111+.6*h)%360)

def test_preview_returns_all_limbs_and_is_explicitly_unapproved(monkeypatch):
 from app.astronomy import factory
 monkeypatch.setattr(factory,"get_astronomy_provider",lambda:FixtureProvider())
 monkeypatch.setattr("app.api.v1.endpoints.panchang.get_settings",
  lambda:Settings(panchang_preview_enabled=True))
 client=TestClient(create_app(Settings()))
 response=client.get("/api/v1/panchang/preview",params={
  "date":"2027-01-01","latitude":18.52,"longitude":73.85,
  "timezone":"Asia/Kolkata","at":"2027-01-01T17:30:00+05:30",
  "ayanamsha_deg":24.0})
 assert response.status_code==200,response.text
 body=response.json()
 assert body["contract_version"]=="v1"
 assert body["current"]["tithi_index"]>=1
 assert body["current"]["nakshatra_index"] in range(1,28)
 assert body["current"]["yoga_index"] in range(1,28)
 assert body["current"]["karana_name"]
 assert body["current"]["vara_name"]=="Shukravara"
 assert body["convention"]["status"]=="preview_only_unapproved"
 assert {item["limb"] for item in body["transitions"]}=={"tithi","karana","nakshatra","yoga"}
 assert len(body["warnings"])==2

def test_preview_disabled_by_default(monkeypatch):
 monkeypatch.setattr("app.api.v1.endpoints.panchang.get_settings",
  lambda:Settings(panchang_preview_enabled=False))
 response=TestClient(create_app(Settings())).get("/api/v1/panchang/preview",params={
  "date":"2027-01-01","latitude":18.52,"longitude":73.85,
  "timezone":"Asia/Kolkata","at":"2027-01-01T17:30:00+05:30",
  "ayanamsha_deg":24.0})
 assert response.status_code==404
