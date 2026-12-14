"""Contract tests for the fail-closed Panchang v1 API."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = {
    "date": "2026-12-13", "latitude": 18.5204, "longitude": 73.8567,
    "timezone": "Asia/Kolkata", "at": "2026-12-13T17:21:00+05:30",
}

def test_conventions_endpoint_reports_no_approved_profile() -> None:
    response = client.get("/api/v1/panchang/conventions")
    assert response.status_code == 200
    assert response.json()["contract_version"] == "v1"
    assert response.json()["profiles"] == []
    assert response.json()["default_profile_id"] is None

def test_panchang_fails_closed_without_approved_profile() -> None:
    response = client.get("/api/v1/panchang", params=BASE)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONVENTION_NOT_APPROVED"
    assert response.json()["error"]["details"]["panchang_date"] == "2026-12-13"

def test_panchang_success_schema_is_advertised_in_openapi() -> None:
    operation = client.get("/openapi.json").json()["paths"]["/api/v1/panchang"]["get"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("/PanchangResponse")
    assert "409" in operation["responses"]

def test_panchang_requires_explicit_at() -> None:
    params = {key: value for key, value in BASE.items() if key != "at"}
    response = client.get("/api/v1/panchang", params=params)
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TIMESTAMP"

def test_panchang_rejects_invalid_date() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "date": "13-12-2026"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_DATE"

def test_panchang_rejects_non_padded_date() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "date": "2026-1-3"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_DATE"

def test_panchang_rejects_invalid_timezone() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "timezone": "Mars/Olympus_Mons"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TIME_ZONE"

def test_panchang_rejects_out_of_range_coordinates() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "latitude": 91})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_COORDINATES"

def test_panchang_rejects_timestamp_offset_mismatch() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "at": "2026-12-13T17:21:00+00:00"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "TIMESTAMP_OFFSET_MISMATCH"

def test_panchang_rejects_timestamp_without_offset() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "at": "2026-12-13T17:21:00"})
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "INVALID_TIMESTAMP"

def test_panchang_rejects_unknown_profile() -> None:
    response = client.get("/api/v1/panchang", params={**BASE, "profile_id": "not-configured"})
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "UNKNOWN_PROFILE"
