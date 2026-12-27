"""Typed failures raised by concrete astronomy providers."""


class AstronomyProviderError(RuntimeError):
    """Base class for unavailable or invalid astronomy-provider results."""


class UnsupportedEphemerisDateError(AstronomyProviderError):
    """The requested instant is outside the loaded ephemeris coverage."""


class SolarEventUnavailableError(AstronomyProviderError):
    """A required sunrise or sunset could not be found for the local date."""
