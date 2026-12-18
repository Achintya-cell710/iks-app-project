# Astronomy Provider Foundation

**Project:** KalaDrishti IKS App  
**Status:** Architecture foundation only; calculation conventions pending final IKS research approval  
**Implementation branch:** feature/backend-astronomy-provider-foundation  
**API contract:** v1 remains unchanged

## 1. Planning decisions

The project lead approved these choices for implementation planning:

| Concern | Planning choice | Approval boundary |
|---|---|---|
| Python astronomy library | Skyfield | Provider implementation pending |
| Planetary/lunar ephemeris | NASA JPL DE440s | File acquisition, checksum and deployment strategy pending |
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
requests. This adapter is an implementation draft, not yet validated against
archived reference fixtures. Before enabling it in the API:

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
