"""Validated location data shared by location-aware API features."""

from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LocationInput(BaseModel):
    """Location details supplied by the client.

    The client obtains coordinates from device geolocation or a manual
    location search. The timezone must be an IANA timezone identifier.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    latitude: float = Field(ge=-90, le=90, description="Latitude in decimal degrees.")
    longitude: float = Field(ge=-180, le=180, description="Longitude in decimal degrees.")
    timezone: str = Field(min_length=1, max_length=64, description="IANA timezone, e.g. Asia/Kolkata.")
    location_label: str | None = Field(default=None, max_length=120)

    @field_validator("timezone")
    @classmethod
    def validate_iana_timezone(cls, value: str) -> str:
        """Reject timezone names that are not present in the IANA database."""
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError("timezone must be a valid IANA timezone identifier") from exc
        return value


class LocationResponse(LocationInput):
    """Location details accepted by the backend and echoed to the client."""
