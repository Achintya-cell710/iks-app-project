# Gate B — Astronomy provider and convention decision record

**Status:** research recommendation; awaiting IKS researcher and project-lead approval  
**Website baseline:** frozen; no frontend, Utsav, or APK files are changed.

## Executive recommendation

Retain **Skyfield + NASA JPL DE440s** as the preferred technical candidate for modern-era geocentric Sun/Moon positions and solar-event calculations. Do not activate it in the Panchang API until the gates below are signed off.

Do not adopt Swiss Ephemeris by default. Its official licensing page describes a dual model: AGPL (with whole-project copyleft implications) or a paid professional licence. That creates a material distribution/licensing decision for this project.

## Provider comparison

| Candidate | Technical fit | Distribution/licensing | Recommendation |
|---|---|---|---|
| Skyfield + JPL DE440s | High-precision planetary/lunar ephemeris; Python API; apparent positions and solar event search | Skyfield is MIT-licensed; JPL ephemeris data provenance and redistribution terms still require a recorded legal review | Preferred candidate |
| Swiss Ephemeris | Mature astronomical library and broad historical coverage | Official dual licensing: AGPL or professional licence; AGPL may require whole application to be AGPL-compatible | Do not select without explicit licensing decision |
| Direct JPL Horizons API | Excellent independent reference and research tool | Network dependency and service availability unsuitable as the sole production calculation engine | Validation/reference source, not runtime dependency |

## Coordinate model

For Tithi, use compatible geocentric apparent ecliptic-of-date Sun and Moon longitudes in the same frame. Tithi is derived from their angular separation. Ayanamsha is not used for Tithi.

For Nakshatra, a sidereal Moon longitude is required. The tropical-to-sidereal conversion must be a separately versioned convention service. Do not hard-code an ayanamsha inside the ephemeris provider.

For Yoga, use the conventionally specified sum of compatible solar and lunar longitudes; confirm the selected sidereal/tropical rule with IKS research before enabling it.

For Karana, use half-Tithi angular intervals and a separately validated traditional name mapping, including the fixed and repeating Karana sequence. Existing pure index functions are not a complete production Karana implementation.

## Sunrise and Panchang-day model

The frozen API contract defines a Panchang day as [local sunrise on date D, local sunrise on date D+1). The supplied `at` instant must lie in this interval.

IMD Rashtriya Panchang documentation states that sunrise/sunset use atmospheric refraction and the Sun's upper limb, with the centre approximately 47 arcminutes below the horizon at apparent sunrise. Skyfield's documented USNO convention uses the Sun's centre 50 arcminutes below the horizon (approximately 0.8333 degrees).

These definitions are close but not identical. **Do not silently equate them.** The project must decide whether the API profile follows the IMD 47-arcminute convention, the Skyfield/USNO 50-arcminute convention, or a separately specified local apparent-horizon model. Record the choice and validate it against archived IMD values with tolerances.

The current provider prototype uses -0.833333 degrees. This remains a candidate setting, not an approved production rule.

## Ayanamsha decision — pending

Lahiri/Chitrapaksha (IAE 1985 candidate) appears in prior research notes but has not been approved. IKS research must confirm:
- exact named definition and source (including which Lahiri/Chitrapaksha realization);
- reference epoch and precession/nutation treatment;
- interpolation or formula implementation and supported date range;
- expected agreement with Rashtriya Panchang nirayana longitudes;
- whether any regional profiles require a different convention.

No sidereal Nakshatra or Yoga output may be represented as authoritative before this decision is recorded.

## Validation gates before provider activation

1. Pin Skyfield to an exact tested version and create a reproducible dependency lock.
2. Obtain DE440s through a documented provisioning process; verify file integrity using a trusted published checksum or independently authenticated manifest. Do not download on application startup or per request.
3. Record the exact kernel name, coverage, provenance, checksum, and provider version in API metadata.
4. Archive full JPL Horizons request parameters and machine-readable responses for multiple epochs, using a matching geocentric apparent ecliptic-of-date definition. Include epochs close to Tithi boundaries.
5. Compare solar events against IMD Rashtriya Panchang station tables across multiple dates and stations, with explicit precision/tolerance. Do not use rounded minute output as a sub-minute reference.
6. Validate sunrise/no-sunrise edge cases, polar regions, timezone database transitions, leap dates, and date-range failures.
7. Validate all 27 Nakshatra boundaries, 27 Yoga boundaries if applicable, 30 Tithi boundaries, and the complete 60-half-Tithi Karana sequence.
8. Validate Current and Udaya separately against approved fixtures, including midnight-crossing transition timestamps and the frozen sunrise-to-next-sunrise interval.
9. Only after IKS research and project-lead approval, register a versioned convention profile and enable successful Panchang responses.

## Existing implementation branch review

The earlier `feature/backend-astronomy-provider-foundation` branch contains a useful Skyfield adapter, provider protocol, diagnostic scripts, preliminary JPL Horizons comparisons and a draft provider report. It is **57 commits ahead and 109 commits behind current main**, so it must not be merged wholesale. Port only individually reviewed files onto a fresh branch based on current main, resolving API/schema changes deliberately.

The local smoke tests and two-date USNO comparison recorded in that branch are preliminary evidence, not acceptance certification. The reported DE440s hash has not been independently verified against an authenticated official checksum.

## Approval record

| Decision | Status | Approver |
|---|---|---|
| Preferred technical candidate: Skyfield + DE440s | Recommended | Project lead review pending |
| Geocentric apparent ecliptic-of-date model for Tithi | Research recommendation | IKS research + project lead pending |
| Ayanamsha / sidereal model | Not selected | IKS research required |
| Sunrise threshold and definition | Not selected | IKS research + project lead required |
| DE440s provisioning/checksum policy | Not approved | Backend lead required |
| Production API activation | Blocked | All validation gates required |

## Sources

- NASA JPL DE440/DE441: https://ssd.jpl.nasa.gov/doc/de440_de441.html
- JPL ephemeris export information: https://ssd.jpl.nasa.gov/planets/eph_export.html
- Skyfield apparent positions: https://rhodesmill.org/skyfield/api-position.html
- Skyfield sunrise/sunset convention: https://rhodesmill.org/skyfield/almanac.html
- IMD Rashtriya Panchang preface: https://packolkata.imd.gov.in/panchang/en/preface
- IMD Rashtriya Panchang explanation: https://packolkata.imd.gov.in/panchang/en/explanation
- Swiss Ephemeris licensing: https://www.astro.com/swisseph/swephinfo_p.htm


## Official IMD reference availability — checked 28 December 2026

The current official Positional Astronomy Centre pages expose two distinct reference products that should not be conflated:

1. **Indian Astronomical Ephemeris 2027:** the IMD IAE page links an `IAE2027.zip` download and describes Part III as sunrise, sunset, moonrise and moonset tables. The page states that the standard reference-system epoch is J2000.5 and the ephemeris argument is terrestrial time. The download archive itself has not yet been inspected in this work session, so exact city coverage, table precision and the usable 2027 station list remain unverified.
2. **Rashtriya Panchang, Saka 1948 / 2026–27:** the official PAC digital edition is available in 14 languages, including Marathi. Its preface describes daily sunrise, sunset, moonrise, moonset, Tithi, Nakshatra, Yoga and Karana information. The daily overview also publishes Lagna and local-midday values for Chennai, Delhi, Kolkata and Mumbai. It is a valuable official comparison source, but its metropolitan-city list does not establish Pune-specific solar timings.
3. **PAC station-wise SMRS tables:** the separate station index currently states coverage from 15 December 2025 through 31 December 2026 and lists Pune and several Maharashtra stations. It does not establish 2027+ station-wise coverage.

Consequently, the official 2026–27 Rashtriya Panchang can be used as an independent cross-check for the published convention and for its named metro locations, subject to reading the detailed methodology. It must not be relabelled as a Pune-specific dataset or treated as approval of KalaDrishti's selected regional observance rules. The 2027 IAE download must be inspected before claiming its city/date coverage. Preserve the distinction between an annual ephemeris, a national Panchang publication, and the PAC station-wise local solar tables.
