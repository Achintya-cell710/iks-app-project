"""Typed v1 Panchang response models. No calculation defaults are defined here."""
from datetime import date as Date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

class LocationData(StrictModel):
    latitude: float
    longitude: float
    location_label: str | None = None

class ConventionData(StrictModel):
    profile_id: str | None = None
    status: Literal["draft", "approved", "deprecated", "unapproved"]
    ephemeris: str | None = None
    ayanamsha: str | None = None
    daily_assignment: str | None = None
    month_system: str | None = None

class SolarEvents(StrictModel):
    sunrise: datetime | None = None
    sunset: datetime | None = None
    next_sunrise: datetime | None = None
    source: str | None = None

class LimbValue(StrictModel):
    index: int = Field(description="Tithi full-month ordinal 1-30; Nakshatra/Yoga 1-27; Karana half-Tithi position 1-60.")
    name: str
    paksha: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    is_active: bool

class VaraValue(StrictModel):
    index: int = Field(description="Local civil weekday index: Sunday=0 through Saturday=6.")
    name: str

class CurrentValues(StrictModel):
    as_of: datetime
    tithi: LimbValue | None = None
    vara: VaraValue | None = None
    nakshatra: LimbValue | None = None
    yoga: LimbValue | None = None
    karana: LimbValue | None = None

class UdayaValues(StrictModel):
    at: datetime | None = None
    tithi: LimbValue | None = None
    vara: VaraValue | None = None
    nakshatra: LimbValue | None = None
    yoga: LimbValue | None = None
    karana: LimbValue | None = None

class Transition(StrictModel):
    limb: Literal["tithi", "nakshatra", "yoga", "karana"]
    from_value: LimbValue | None = Field(default=None, alias="from")
    to: LimbValue | None = None
    at: datetime
    panchang_date: Date = Field(description="Source sunrise-based Panchang-day label; may differ from civil date in at.")

class WarningItem(StrictModel):
    code: str
    message: str
    details: dict[str, object] | None = None

class PanchangResponse(StrictModel):
    contract_version: Literal["v1"] = "v1"
    date: Date = Field(description="Sunrise-based Panchang-day label: local Gregorian date on which this day's sunrise occurs.")
    timezone: str
    location: LocationData
    convention: ConventionData
    solar_events: SolarEvents
    current: CurrentValues
    udaya: UdayaValues
    transitions: list[Transition] = Field(default_factory=list)
    warnings: list[WarningItem] = Field(default_factory=list)

class ConventionProfile(StrictModel):
    profile_id: str
    name: str
    status: Literal["draft", "approved", "deprecated"]

class ConventionListResponse(StrictModel):
    contract_version: Literal["v1"] = "v1"
    profiles: list[ConventionProfile] = Field(default_factory=list)
    default_profile_id: str | None = None
    note: str
