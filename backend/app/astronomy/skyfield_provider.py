"""Skyfield adapter using a locally provisioned JPL DE440s kernel.

The adapter never downloads ephemeris data. Provision and verify the .bsp file
outside the application process, then pass its local path to from_file().
"""
from datetime import date, datetime, time, timedelta, timezone
import math
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.astronomy.errors import (
    SolarEventUnavailableError,
)
from app.astronomy.models import (
    GeocentricApparentEclipticLongitudes,
    SunriseDayEvents,
)

SUNRISE_HORIZON_DEGREES = -0.8333333333333334
EPHEMERIS_ID = "de440s"


class SkyfieldAstronomyProvider:
    """AstronomyProvider backed by a preloaded Skyfield JPL kernel.

    Skyfield is imported lazily so the rest of the backend and its tests can
    load without importing the optional astronomy dependency.
    """

    def __init__(self, ephemeris, timescale, horizon_degrees: float = SUNRISE_HORIZON_DEGREES):
        if isinstance(horizon_degrees, bool) or not isinstance(horizon_degrees, (int, float)):
            raise ValueError("horizon_degrees must be a finite angle between -90 and 90 degrees")
        if not math.isfinite(horizon_degrees) or not -90.0 <= horizon_degrees <= 90.0:
            raise ValueError("horizon_degrees must be a finite angle between -90 and 90 degrees")
        self._ephemeris = ephemeris
        self._timescale = timescale
        self._horizon_degrees = float(horizon_degrees)
        self._earth = ephemeris["earth"]
        self._sun = ephemeris["sun"]
        self._moon = ephemeris["moon"]

    @classmethod
    def from_file(cls, ephemeris_path: str | Path):
        """Load an already-downloaded local BSP file; never access the network."""
        from skyfield.api import load, load_file

        path = Path(ephemeris_path).expanduser()
        if path.name.lower() != "de440s.bsp":
            raise ValueError("The planning adapter requires the explicitly named de440s.bsp kernel.")
        if not path.is_file():
            raise FileNotFoundError(f"Ephemeris file does not exist: {path}")
        ephemeris = load_file(str(path))
        timescale = load.timescale(builtin=True)
        return cls(ephemeris, timescale)

    @staticmethod
    def _require_utc_datetime(value: datetime) -> None:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("instant_utc must be a timezone-aware datetime")
        if value.utcoffset() != timedelta(0):
            raise ValueError("instant_utc must have a zero UTC offset")

    @staticmethod
    def _as_utc_datetime(skyfield_time) -> datetime:
        value = skyfield_time.utc_datetime()
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)

    def apparent_geocentric_ecliptic_longitudes(
        self, instant_utc: datetime
    ) -> GeocentricApparentEclipticLongitudes:
        self._require_utc_datetime(instant_utc)
        from skyfield.framelib import ecliptic_frame

        t = self._timescale.from_datetime(instant_utc)
        earth_at = self._earth.at(t)
        sun_apparent = earth_at.observe(self._sun).apparent()
        moon_apparent = earth_at.observe(self._moon).apparent()
        _, sun_longitude, _ = sun_apparent.frame_latlon(ecliptic_frame)
        _, moon_longitude, _ = moon_apparent.frame_latlon(ecliptic_frame)

        return GeocentricApparentEclipticLongitudes(
            instant_utc=instant_utc.astimezone(timezone.utc),
            sun_longitude_deg=float(sun_longitude.degrees) % 360.0,
            moon_longitude_deg=float(moon_longitude.degrees) % 360.0,
        )

    def _local_midnight(self, local_date: date, zone: ZoneInfo) -> datetime:
        return datetime.combine(local_date, time.min, tzinfo=zone)

    def _find_event(self, observer, target, start_local: datetime, end_local: datetime, rising: bool):
        from skyfield import almanac

        start = self._timescale.from_datetime(start_local)
        end = self._timescale.from_datetime(end_local)
        finder = almanac.find_risings if rising else almanac.find_settings
        times, visible = finder(
            observer,
            target,
            start,
            end,
            horizon_degrees=self._horizon_degrees,
        )
        valid = [event for event, occurred in zip(times, visible) if bool(occurred)]
        if not valid:
            event_name = "sunrise" if rising else "sunset"
            raise SolarEventUnavailableError(
                f"No {event_name} was found for local date {start_local.date().isoformat()}."
            )
        return self._as_utc_datetime(valid[0])

    def sunrise_day(
        self,
        local_date: date,
        latitude_deg: float,
        longitude_deg: float,
        timezone_name: str,
    ) -> SunriseDayEvents:
        if not isinstance(local_date, date) or isinstance(local_date, datetime):
            raise ValueError("local_date must be a date, not a datetime")
        for value, field_name, lower, upper in (
            (latitude_deg, "latitude_deg", -90.0, 90.0),
            (longitude_deg, "longitude_deg", -180.0, 180.0),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{field_name} must be a finite number between {lower} and {upper}")
            if not math.isfinite(value) or not lower <= value <= upper:
                raise ValueError(f"{field_name} must be a finite number between {lower} and {upper}")
        try:
            zone = ZoneInfo(timezone_name)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ValueError("timezone_name must be a valid IANA timezone") from exc

        from skyfield.api import wgs84

        observer = self._earth + wgs84.latlon(
            latitude_degrees=latitude_deg,
            longitude_degrees=longitude_deg,
        )
        day_start = self._local_midnight(local_date, zone)
        next_day_start = self._local_midnight(local_date + timedelta(days=1), zone)
        following_day_start = self._local_midnight(local_date + timedelta(days=2), zone)

        sunrise = self._find_event(observer, self._sun, day_start, next_day_start, rising=True)
        sunset = self._find_event(observer, self._sun, day_start, next_day_start, rising=False)
        next_sunrise = self._find_event(
            observer, self._sun, next_day_start, following_day_start, rising=True
        )

        if not sunrise < sunset < next_sunrise:
            raise SolarEventUnavailableError(
                "Solar events did not form a valid sunrise, sunset, next-sunrise sequence."
            )
        return SunriseDayEvents(
            sunrise_utc=sunrise,
            sunset_utc=sunset,
            next_sunrise_utc=next_sunrise,
        )
