"""Validated location data shared by location-aware API features."""
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from pydantic import BaseModel, ConfigDict, Field, field_validator

class LocationInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezone: str = Field(min_length=1, max_length=64, description="IANA timezone, e.g. Asia/Kolkata.")
    location_label: str | None = Field(default=None, max_length=120)

    @field_validator("timezone")
    @classmethod
    def validate_iana_timezone(cls, value: str) -> str:
        try: ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError("timezone must be a valid IANA timezone identifier") from exc
        return value

class LocationResponse(LocationInput):
    """Validated location echoed to the client."""
