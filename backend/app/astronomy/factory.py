"""Fail-closed construction and status for the optional Skyfield provider."""
from dataclasses import dataclass
from functools import lru_cache

from app.astronomy.skyfield_provider import SkyfieldAstronomyProvider
from app.core.config import get_settings

@dataclass(frozen=True, slots=True)
class AstronomyProviderStatus:
    enabled: bool
    available: bool
    provider: str | None
    ephemeris: str | None
    reason: str

@lru_cache(maxsize=1)
def get_astronomy_provider() -> SkyfieldAstronomyProvider | None:
    """Load DE440s only when explicitly enabled and checksum configured."""
    settings=get_settings()
    if not settings.astronomy_provider_enabled:
        return None
    if not settings.astronomy_ephemeris_path or not settings.astronomy_ephemeris_sha256:
        return None
    try:
        return SkyfieldAstronomyProvider.from_file(
            settings.astronomy_ephemeris_path,
            settings.astronomy_ephemeris_sha256,
        )
    except (OSError, ValueError, ImportError):
        return None

def astronomy_provider_status() -> AstronomyProviderStatus:
    settings=get_settings()
    if not settings.astronomy_provider_enabled:
        return AstronomyProviderStatus(False,False,None,None,"disabled_by_configuration")
    if not settings.astronomy_ephemeris_path or not settings.astronomy_ephemeris_sha256:
        return AstronomyProviderStatus(True,False,None,None,"kernel_path_or_checksum_missing")
    provider=get_astronomy_provider()
    if provider is None:
        return AstronomyProviderStatus(True,False,None,"de440s","kernel_unavailable_or_checksum_invalid")
    return AstronomyProviderStatus(True,True,"skyfield","de440s","ready")
