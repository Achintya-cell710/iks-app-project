"""Public readiness endpoint never exposes kernel paths or enables calculations."""
from fastapi.testclient import TestClient
from app.main import create_app
from app.core.config import Settings

def test_engine_status_is_safe_and_fail_closed(monkeypatch):
    from app.astronomy import factory
    monkeypatch.setattr(factory,"get_settings",lambda:Settings(astronomy_provider_enabled=False))
    factory.get_astronomy_provider.cache_clear()
    client=TestClient(create_app(Settings()))
    response=client.get("/api/v1/panchang/engine-status")
    assert response.status_code==200
    body=response.json()
    assert body["provider_enabled"] is False
    assert body["provider_available"] is False
    assert body["calculations_activated"] is False
    assert "path" not in str(body).lower()
    factory.get_astronomy_provider.cache_clear()
