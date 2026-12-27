"""Configuration tests for fail-closed optional astronomy provider."""
import pytest
from app.astronomy import factory
from app.core.config import Settings

def test_provider_disabled_by_default(monkeypatch):
    monkeypatch.setattr(factory,"get_settings",lambda:Settings(astronomy_provider_enabled=False))
    factory.get_astronomy_provider.cache_clear()
    assert factory.get_astronomy_provider() is None
    status=factory.astronomy_provider_status()
    assert status.available is False
    assert status.reason=="disabled_by_configuration"
    factory.get_astronomy_provider.cache_clear()

def test_missing_kernel_configuration_fails_closed(monkeypatch):
    monkeypatch.setattr(factory,"get_settings",lambda:Settings(
        astronomy_provider_enabled=True,
        astronomy_ephemeris_path=None,
        astronomy_ephemeris_sha256=None,
    ))
    factory.get_astronomy_provider.cache_clear()
    assert factory.get_astronomy_provider() is None
    assert factory.astronomy_provider_status().reason=="kernel_path_or_checksum_missing"
    factory.get_astronomy_provider.cache_clear()

def test_invalid_kernel_checksum_fails_closed(monkeypatch):
    monkeypatch.setattr(factory,"get_settings",lambda:Settings(
        astronomy_provider_enabled=True,
        astronomy_ephemeris_path="/tmp/de440s.bsp",
        astronomy_ephemeris_sha256="bad",
    ))
    monkeypatch.setattr(factory.SkyfieldAstronomyProvider,"from_file",
        lambda *args: (_ for _ in ()).throw(ValueError("bad checksum")))
    factory.get_astronomy_provider.cache_clear()
    assert factory.get_astronomy_provider() is None
    assert factory.astronomy_provider_status().reason=="kernel_unavailable_or_checksum_invalid"
    factory.get_astronomy_provider.cache_clear()
