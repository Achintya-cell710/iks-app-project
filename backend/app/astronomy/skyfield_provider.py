"""Skyfield adapter using a locally provisioned JPL DE440s kernel.

The adapter never downloads ephemeris data. Provision and verify the .bsp file
outside the application process, then pass its local path to from_file().
"""
from datetime import date, datetime, time, timedelta, timezone
import hashlib
import hmac
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.astronomy.errors import (
    SolarEventUnavailableError,
    UnsupportedEphemerisDateError,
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
        self._ephemeris = ephemeris
        self._timescale = timescale
        self._horizon_degrees = float(horizon_degrees)
        self._earth = ephemeris["earth"]
        self._sun = ephemeris["sun"]
        self._moon = ephemeris["moon"]

    @staticmethod
    def sha256_file(path: Path) -> str:
        """Return the SHA-256 digest of a local ephemeris file."""
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    @classmethod
    def from_file(cls, ephemeris_path: str | Path, expected_sha256: str):
        """Load a pre-provisioned BSP only after a caller-supplied digest matches.

        The expected digest must come from an independently authenticated
        manifest/configuration. This method never downloads data or chooses
        a checksum on the caller's behalf.
        """
        import re

        path = Path(ephemeris_path).expanduser()
        if path.name.lower() != "de440s.bsp":
            raise ValueError("The planning adapter requires the explicitly named de440s.bsp kernel.")
        if not path.is_file():
            raise FileNotFoundError(f"Ephemeris file does not exist: {path}")
        if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
            raise ValueError("A trusted 64-character SHA-256 checksum is required.")
        actual_sha256 = cls.sha256_file(path)
        if not hmac.compare_digest(actual_sha256.lower(), expected_sha256.lower()):
            raise ValueError("DE440s SHA-256 checksum mismatch; refusing to load ephemeris.")

        from skyfield.api import load, load_file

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
        from skyfield.errors import EphemerisRangeError
        from skyfield.framelib import ecliptic_frame

        try:
            t = self._timescale.from_datetime(instant_utc)
            earth_at = self._earth.at(t)
            sun_apparent = earth_at.observe(self._sun).apparent()
            moon_apparent = earth_at.observe(self._moon).apparent()
            _, sun_longitude, _ = sun_apparent.frame_latlon(ecliptic_frame)
            _, moon_longitude, _ = moon_apparent.frame_latlon(ecliptic_frame)
        except EphemerisRangeError as exc:
            raise UnsupportedEphemerisDateError(
                "The requested instant is outside the loaded ephemeris coverage."
            ) from exc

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
        if not -90.0 <= latitude_deg <= 90.0:
            raise ValueError("latitude_deg must be between -90 and 90")
        if not -180.0 <= longitude_deg <= 180.0:
            raise ValueError("longitude_deg must be between -180 and 180")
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

        try:
            sunrise = self._find_event(observer, self._sun, day_start, next_day_start, rising=True)
            sunset = self._find_event(observer, self._sun, day_start, next_day_start, rising=False)
            next_sunrise = self._find_event(
                observer, self._sun, next_day_start, following_day_start, rising=True
            )
        except SolarEventUnavailableError:
            raise
        except __import__("skyfield.errors", fromlist=["EphemerisRangeError"]).EphemerisRangeError as exc:
            raise UnsupportedEphemerisDateError(
                "The requested date is outside the loaded ephemeris coverage."
            ) from exc

        if not sunrise < sunset < next_sunrise:
            raise SolarEventUnavailableError(
                "Solar events did not form a valid sunrise, sunset, next-sunrise sequence."
            )
        return SunriseDayEvents(
            sunrise_utc=sunrise,
            sunset_utc=sunset,
            next_sunrise_utc=next_sunrise,
        )
