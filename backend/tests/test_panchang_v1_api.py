"""Contract tests for Panchang v1 fail-closed API surface."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/api/v1/panchang"
VALID = {"date": "2026-12-13", "latitude": 18.5204, "longitude": 73.8567,
         "timezone": "Asia/Kolkata", "at": "2026-12-13T17:21:00+05:30"}

def test_conventions_returns_empty_until_profiles_are_approved():
    response = client.get(BASE + "/conventions")
    assert response.status_code == 200
    assert response.json() == {"contract_version": "v1", "profiles": []}

def test_panchang_fails_closed_without_approved_profile():
    response = client.get(BASE, params=VALID)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONVENTION_NOT_APPROVED"

def test_panchang_rejects_timestamp_offset_mismatch():
    params = {**VALID, "at": "2026-12-13T17:21:00+00:00"}
    response = client.get(BASE, params=params)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "TIMESTAMP_OFFSET_MISMATCH"

def test_panchang_rejects_invalid_coordinates():
    response = client.get(BASE, params={**VALID, "latitude": 91})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_LATITUDE"

def test_panchang_rejects_unknown_timezone():
    response = client.get(BASE, params={**VALID, "timezone": "Mars/Olympus"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TIME_ZONE"

def test_panchang_rejects_timestamp_without_offset():
    params = {**VALID, "at": "2026-12-13T17:21:00"}
    response = client.get(BASE, params=params)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TIMESTAMP"

def test_panchang_rejects_unknown_profile():
    response = client.get(BASE, params={**VALID, "profile_id": "not-a-profile"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "UNKNOWN_PROFILE"
