# Astronomy Provider Foundation

**Project:** KalaDrishti IKS App  
**Status:** Provider implementation draft with initial two-date sunrise comparison; calculation conventions pending final IKS research approval  
**Implementation branch:** feature/backend-astronomy-provider-foundation  
**API contract:** v1 remains unchanged

## 1. Planning decisions

The project lead approved these choices for implementation planning:

| Concern | Planning choice | Approval boundary |
|---|---|---|
| Python astronomy library | Skyfield 1.55 observed locally | Adapter implemented; version range still needs a reproducible lock |
| Planetary/lunar ephemeris | NASA JPL DE440s | Loaded locally; acquisition, official checksum verification and deployment strategy pending |
| Position origin | Geocentric | Planning choice |
| Position type | Apparent | Planning choice |
| Ayanamsha | Lahiri / IAE 1985 candidate | **Not approved; Ziyan's research review required** |
| Sunrise | Skyfield event search with solar-centre altitude threshold of -0.8333 degrees | Planning choice; edge-case and reference validation pending |
| Initial date range | 1849–2150, subject to actual DE440s coverage and validation | Proposed, not a promise of supported API range |

This record does not approve authoritative Panchang calculations or permit the API to return live Panchang values.

## 2. Architecture boundary

The backend exposes a small AstronomyProvider protocol in
backend/app/astronomy/provider.py. Panchang services consume this protocol
and must not import Skyfield directly.

The protocol has two responsibilities:

1. Return apparent geocentric ecliptic longitudes of the Sun and Moon at an
   explicitly supplied instant.
2. Return sunrise, sunset and next sunrise for a WGS84 location, local date
   and IANA timezone.

Provider outputs use shared immutable dataclasses in
backend/app/astronomy/models.py. Instants crossing the provider boundary
are timezone-aware UTC datetimes. Conversion to the requested local timezone
belongs in the Panchang service/presentation boundary, not in angular math.

## 3. Coordinate and calculation separation

- The provider returns compatible Sun/Moon longitudes in one documented
  apparent geocentric ecliptic coordinate convention.
- The existing Tithi and Karana functions consume the angular separation
  between Sun and Moon.
- The existing Yoga function consumes compatible Sun and Moon longitudes.
- Nakshatra requires a sidereal Moon longitude. Tropical-to-sidereal
  conversion must be a separate convention service; it must not be silently
  hard-coded into the ephemeris provider.
- Lahiri/IAE 1985 remains a candidate until the research review approves the
  exact definition and reference epoch.
- Traditional name mapping, regional month names and festival rules remain
  separate domain layers.

## 4. Sunrise-day semantics

For request date D and IANA timezone Z, the provider must find the
sunrise occurring on local Gregorian date D and the sunrise on local date
D + 1. The Panchang day is the half-open interval
[sunrise(D), sunrise(D + 1)).

The proposed -0.8333-degree solar-centre altitude threshold approximates
standard apparent sunrise (solar radius plus average refraction). It is a
calculation convention, not a claim about observed local horizon conditions.
Elevation, terrain/horizon obstruction, atmospheric variability, polar
no-sunrise/no-sunset cases and timezone database behavior need explicit
handling and reference tests before production use.

## 5. Skyfield implementation requirements

A first Skyfield adapter now exists in
`backend/app/astronomy/skyfield_provider.py`. It accepts a locally provisioned
`de440s.bsp`, uses Skyfield's built-in time-scale tables, calculates apparent
geocentric ecliptic longitudes, and searches local civil dates for sunrise,
sunset and next sunrise. It does not download data at import time or during
requests. A local smoke test successfully loaded DE440s and produced Sun/Moon
longitudes and Pune solar events for 18 December 2026. A first independent
sunrise/sunset comparison against the USNO one-day API is recorded in Section
7. These are initial smoke-test results, not comprehensive astronomical
validation. Before enabling it in the API:

- Review and pin the Skyfield dependency/version; the current requirement is `skyfield>=1.49,<2.0`.
- Define how DE440s is acquired, cached, checksum-verified and updated in
  development, CI and deployment. The adapter currently requires a local file
  named `de440s.bsp`; it does not verify a cryptographic checksum yet. Do not
  download ephemeris files at import time or during an API request.
- Record the exact ephemeris filename/version and provenance in provider
  metadata.
- Confirm Skyfield's apparent-position and coordinate-frame APIs against
  official documentation and archived independent reference values.
- Ensure provider date-range failures become typed, fail-closed service
  errors; never silently fall back to another ephemeris.
- Define a deterministic policy for missing sunrise/sunset and polar cases.
- Keep all returned instants timezone-aware and normalized to UTC.

## 6. Validation gates before live API integration

1. Ziyan confirms or revises the Lahiri/IAE 1985 candidate and supplies
   authoritative terminology/reference evidence.
2. The project lead approves a versioned calculation profile.
3. Provider tests cover known Sun/Moon positions and sunrise events against
   selected, archived references with documented tolerances.
4. Domain tests cover Tithi, Nakshatra, Yoga and Karana boundaries, including
   Karana positions 1, 2, 57, 58, 59 and 60.
5. Panchang service tests verify Current and Udaya independently and enforce
   at within [sunrise, next_sunrise).
6. IMD fixtures are archived with edition, station/location, timezone,
   source page and expected precision before they are treated as acceptance
   tests.

Until these gates pass and the convention profile is approved, the existing
Panchang endpoint must remain fail-closed.


## 7. Initial local smoke test and independent sunrise comparison

**Local environment:** Windows, Python 3.14, Skyfield 1.55.  
**Kernel:** `de440s.bsp`, local file size 32,726,016 bytes.  
**Locally calculated SHA-256:** `c1c7feab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2`.

The hash above is recorded from the developer's local `Get-FileHash`
output only. It has not yet been independently checked against an official
published checksum or authenticated manifest.

### Skyfield output

For 18 December 2026 at 06:00 UTC, Pune (18.5204 N, 73.8567 E):

- Apparent geocentric ecliptic Sun longitude: approximately 266.317317633 degrees.
- Apparent geocentric ecliptic Moon longitude: approximately 8.340268062 degrees.
- Sunrise: 07:00:23.779 IST.
- Sunset: 18:01:41.443 IST.
- Next sunrise: 19 December 07:00:55.711 IST.

The sunrise-day chronological assertion passed:
`sunrise < sunset < next_sunrise`.

### USNO comparison

The developer queried the USNO Astronomical Applications API
`/api/rstt/oneday` for the same coordinates and timezone (UTC+05:30).
USNO returned event times to the nearest minute.

| Local date | Event | Skyfield | USNO displayed | Difference from displayed minute |
|---|---|---:|---:|---:|
| 2026-12-18 | Sunrise | 07:00:23.779 | 07:00 | 23.8 seconds |
| 2026-12-18 | Sunset | 18:01:41.443 | 18:02 | 18.6 seconds |
| 2026-12-19 | Sunrise | 07:00:55.711 | 07:01 | 4.3 seconds |

These values are consistent with a source that reports only minute precision.
They are encouraging cross-checks for these two dates and this one location;
they do not establish sub-minute accuracy, validate the Sun/Moon longitude
frame, or prove accuracy across dates and latitudes. The USNO rounded display
must not be treated as an exact reference instant.

### Remaining verification work

- Independently verify the DE440s file checksum and provenance.
- Obtain a reference with documented precision for apparent geocentric
  ecliptic Sun/Moon longitudes.
- Expand sunrise comparisons across multiple dates and locations, including
  edge cases and polar no-event behavior.
- Define and test a reproducible ephemeris provisioning process for CI and
  deployment.
- Keep the provider out of the live Panchang API until the convention profile
  and validation gates in Section 6 are approved.
