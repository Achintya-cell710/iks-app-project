"""Panchang API v1 response schemas. No astronomical calculations live here."""
from datetime import date as Date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

ConventionStatus = Literal["draft", "approved", "deprecated", "unapproved"]

class ErrorBody(BaseModel):
    code: str
    message: str
    details: dict = Field(default_factory=dict)

class ErrorEnvelope(BaseModel):
    error: ErrorBody

class Location(BaseModel):
    latitude: float
    longitude: float
    location_label: str | None = None

class Convention(BaseModel):
    profile_id: str | None = None
    status: ConventionStatus = "unapproved"
    ephemeris: str | None = None
    ayanamsha: str | None = None
    daily_assignment: str | None = None
    month_system: str | None = None

class SolarEvents(BaseModel):
    sunrise: str | None = None
    sunset: str | None = None
    next_sunrise: str | None = None
    source: str | None = None

class Limb(BaseModel):
    index: int
    name: str
    paksha: Literal["Shukla", "Krishna"] | None = None
    starts_at: str | None = None
    ends_at: str | None = None
    is_active: bool

class Vara(BaseModel):
    index: int
    name: str

class PanchangLimbs(BaseModel):
    tithi: Limb | None = None
    vara: Vara | None = None
    nakshatra: Limb | None = None
    yoga: Limb | None = None
    karana: Limb | None = None

class Transition(BaseModel):
    limb: Literal["tithi", "nakshatra", "yoga", "karana"]
    from_: Limb | None = Field(default=None, alias="from")
    to: Limb | None = None
    at: str
    panchang_date: Date

    model_config = ConfigDict(populate_by_name=True)

class Warning(BaseModel):
    code: str
    message: str
    details: dict | None = None

class PanchangResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    date: Date
    timezone: str
    location: Location
    convention: Convention
    solar_events: SolarEvents
    current: PanchangLimbs
    udaya: PanchangLimbs
    transitions: list[Transition] = Field(default_factory=list)
    warnings: list[Warning] = Field(default_factory=list)

class ConventionProfile(BaseModel):
    profile_id: str
    name: str
    status: ConventionStatus
    description: str | None = None

class ConventionsResponse(BaseModel):
    contract_version: Literal["v1"] = "v1"
    profiles: list[ConventionProfile] = Field(default_factory=list)


class PreviewLocation(BaseModel):
    latitude: float
    longitude: float

class PreviewConvention(BaseModel):
    profile_id: str
    ayanamsha: str
    status: Literal["preview_only_unapproved"]

class PreviewSolarEvents(BaseModel):
    sunrise: str
    sunset: str
    next_sunrise: str

class PreviewRahuKaal(BaseModel):
    local_date: Date
    timezone: str
    segment: int = Field(ge=1, le=8)
    starts_at: str
    ends_at: str
    duration_minutes: float = Field(gt=0)
    status: Literal["preview_only_unapproved"]

class PreviewCurrentLimbs(BaseModel):
    tithi_index: int = Field(ge=1, le=30)
    karana_index: int = Field(ge=1, le=60)
    karana_name: str
    nakshatra_index: int = Field(ge=1, le=27)
    yoga_index: int = Field(ge=1, le=27)
    vara_index: int = Field(ge=1, le=7)
    vara_name: str

class PreviewUdaya(BaseModel):
    tithi_index: int = Field(ge=1, le=30)

class PreviewTransition(BaseModel):
    limb: Literal["tithi", "nakshatra", "yoga", "karana"]
    from_index: int = Field(ge=1)
    to_index: int = Field(ge=1)
    at: str

class PreviewWarning(BaseModel):
    code: str
    message: str

class PanchangPreviewResponse(BaseModel):
    """Non-production calculation preview; never an approved Panchang result."""
    contract_version: Literal["v1"] = "v1"
    date: Date
    timezone: str
    location: PreviewLocation
    convention: PreviewConvention
    solar_events: PreviewSolarEvents
    rahu_kaal: PreviewRahuKaal
    current: PreviewCurrentLimbs
    udaya: PreviewUdaya
    transitions: list[PreviewTransition]
    warnings: list[PreviewWarning]
