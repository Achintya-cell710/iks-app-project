# Astronomy Provider Foundation

**Project:** KalaDrishti IKS App  
**Status:** Local v1 upper-limb apparent sunrise convention approved by project lead on 2026-12-22; provider validation and ephemeris provenance gates remain open  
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
| Sunrise | Standard upper-limb apparent sunrise: solar-centre altitude threshold -0.8333333333333334 degrees (approximately 50 arcminutes below geometric horizon) | **Approved for local v1 by project lead on 2026-12-22**; real-kernel and independent reference validation still required |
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

The approved local v1 convention uses the Sun's apparent upper limb, represented
by a solar-centre altitude threshold of -0.8333333333333334 degrees (about
50 arcminutes: approximately 34 arcminutes of average horizon refraction plus
16 arcminutes of solar semidiameter). It is a standardized astronomical
calculation convention, not a claim about observed local horizon conditions
or a universal convention followed by every Indian Panchang tradition.

V1 assumes a sea-level observer, no elevation correction, and a flat,
unobstructed horizon. It does not model local terrain, buildings, variable
atmospheric refraction, or observer elevation. Missing sunrise or sunset,
polar no-event cases, unsupported dates, and invalid chronology remain
fail-closed. The selected sunrise's local Gregorian date labels the Panchang
day, and the interval is [sunrise, next sunrise) in UTC instants.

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

1. The local v1 sunrise convention is approved by the project lead; the
   separate sidereal/ayanamsha convention remains unapproved and requires
   research approval before Nakshatra/Yoga and other sidereal outputs.
2. Verify the DE440s kernel's authoritative provenance and checksum, and pin
   reproducible Skyfield/dependency versions.
3. Run real-kernel sunrise tests for Pune, DST spring-forward and fall-back,
   and polar no-event cases; archive the actual run evidence.
4. Compare sunrise/sunset against independent references at multiple dates
   and locations using matching event definitions and documented tolerances.
5. Provider tests cover known Sun/Moon positions and sunrise events against
   selected, archived references with documented tolerances.
6. Domain tests cover Tithi, Nakshatra, Yoga and Karana boundaries, including
   Karana positions 1, 2, 57, 58, 59 and 60.
7. Panchang service tests verify Current and Udaya independently and enforce
   at within [sunrise, next_sunrise).
8. IMD fixtures are archived with edition, station/location, timezone,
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


## 8. Initial Sun/Moon longitude cross-check against JPL Horizons

**Epoch:** 2026-12-18 06:00:00 UTC  
**Observer:** geocenter (Earth center)  
**Horizons output:** observer ecliptic longitude/latitude, quantity 31  
**Horizons ephemeris source shown in returned output:** DE441  
**Skyfield local kernel:** DE440s

JPL Horizons returned the following apparent geocentric ecliptic longitudes:

| Body | Skyfield + DE440s | JPL Horizons + DE441 | Skyfield minus Horizons |
|---|---:|---:|---:|
| Sun | 266.317317632843° | 266.3173047° | +0.000012932843° (+0.04656 arcsec) |
| Moon | 8.340268062168° | 8.3402561° | +0.000011962168° (+0.04306 arcsec) |

Horizons' returned column description identifies its output as apparent
observer-centered IAU76/80 ecliptic-of-date longitude and latitude, including
light-time, gravitational deflection and stellar aberration. Skyfield's
`ecliptic_frame` is documented as the true ecliptic and equinox of date.
These are closely related of-date apparent coordinate products, but the
frame models and correction details must be confirmed as exactly equivalent
before interpreting the small residuals as a pure ephemeris difference.

**Interpretation:** the observed longitude residuals are both about 0.05
arcseconds, which is encouraging. This is not yet a strict apples-to-apples
accuracy certification because the local Skyfield run used DE440s while the
Horizons response explicitly reports DE441. Horizons also prints longitude
to seven decimal places, limiting the precision of the comparison.

### Required follow-up before accepting longitude accuracy

- Repeat the comparison with Horizons configured to use DE440/DE440s if
  supported, or otherwise document the DE441-vs-DE440s difference.
- Confirm the exact ecliptic-of-date frame model and apparent corrections
  used by both systems.
- Compare additional epochs across the supported date range, including
  dates near angular wrap and Tithi boundaries.
- Archive the full Horizons request parameters and response alongside the
  expected values and tolerances.
- Do not infer sidereal longitudes or approve an ayanamsha from this tropical
  longitude comparison.

This cross-check is preliminary evidence only. It does not change the
fail-closed API policy or approve a Panchang calculation convention.


## 9. Multi-epoch Tithi sensitivity diagnostic

A diagnostic script has been added at
`backend/scripts/astronomy_tithi_sensitivity.py`. It evaluates five
representative UTC epochs across the year (December 2026 and the March, June,
September and December 2027 seasonal markers). For each epoch it prints:

- apparent geocentric ecliptic Sun and Moon longitudes;
- Moon-Sun elongation;
- the existing pure-function Tithi index; and
- angular distance to the nearest 12-degree Tithi boundary.

Run from the `backend/` directory:

```powershell
python scripts/astronomy_tithi_sensitivity.py data/ephemeris/de440s.bsp
```

The script is a reproducible diagnostic, not an independent reference test.
Its output should be used to select comparison epochs for JPL Horizons,
including at least one epoch close to a Tithi boundary. A small longitude
residual matters most near a boundary; a matching Tithi index at a point far
from a boundary is a weaker test.

The next validation step is to compare each reported epoch with JPL Horizons
using the same geocentric apparent ecliptic-of-date coordinate definition
and, where possible, the same ephemeris. Record the full request and output,
not just rounded values. For the boundary-focused case, obtain a Horizons
comparison at the same instant and verify that the elongation residual is
small enough that the Tithi classification is unchanged outside a documented
boundary tolerance.

No sidereal conversion or ayanamsha is used for Tithi. The Tithi index is
based on the angular separation of Sun and Moon in the same compatible
geocentric frame. This does not approve Nakshatra/Yoga sidereal conventions
or the broader Panchang profile.


## 10. Targeted Tithi-boundary epoch selection

The five-epoch diagnostic output showed the closest sampled boundary at
2027-03-20 12:00 UTC, with elongation 154.179340704 degrees (Tithi 13),
1.820659296 degrees from the nearest 12-degree boundary. This is not close
enough to serve as a boundary acceptance test.

A second developer script has been added:
`backend/scripts/find_next_tithi_boundary.py`. It scans forward from a
specified UTC epoch, brackets the next 12-degree elongation crossing, and
bisects the interval to estimate the crossing time using the local Skyfield
kernel. It is a candidate-epoch finder only; its output is not an independent
reference.

Run from `backend/` after pulling the branch:

```powershell
python -m scripts.find_next_tithi_boundary data/ephemeris/de440s.bsp
```

The default start epoch is 2027-03-20 12:00 UTC. Use the returned
`boundary_estimate_utc` as the exact epoch for a JPL Horizons request with
the same geocentric apparent ecliptic-of-date coordinate quantity. Compare
the elongation (Moon longitude minus Sun longitude, modulo 360 degrees) and
the boundary location. Do not infer the correct Tithi from a rounded
longitude display alone; compare unrounded machine-readable values where
available and document the precision of each source.


### Boundary finder correction (2026-12-18)

The first run of `find_next_tithi_boundary.py` exposed a diagnostic-script
bug: it searched for 12 degrees of additional elongation from the start
instant, rather than the next multiple of 12 degrees. For the supplied start
elongation of 154.179340704 degrees, the correct next boundary is 156 degrees,
not 166.179 degrees. The script has been corrected to target the next
12-degree multiple and now reports both initial and final bisection bracket
widths. The earlier 166.179-degree output must not be used as a Tithi
boundary reference. Re-run the corrected script before requesting the
boundary-focused Horizons comparison.


## 11. Boundary-focused Sun/Moon cross-check against JPL Horizons

**Candidate boundary epoch from the corrected local finder:** 2027-03-20
15:15:46.453857 UTC  
**Horizons table epoch displayed:** 2027-03-20 15:15:46.4540 UT
(the API rounded the requested epoch to its displayed time precision)  
**Observer:** geocenter, `CENTER='500@399'`  
**Targets:** Sun (10) and Moon (301), queried separately  
**Ephemeris source reported by Horizons:** DE441  
**Local Skyfield kernel:** DE440s  
**Horizons quantity:** 31 (observer-centered apparent ecliptic longitude
and latitude), angle format degrees, CSV output.

The developer ran the Horizons API with `EPHEM_TYPE='OBSERVER'`,
`CENTER='500@399'`, the same discrete `TLIST` epoch for both targets,
`QUANTITIES='31'`, `ANG_FORMAT='DEG'`, `EXTRA_PREC='YES'` and
`CSV_FORMAT='YES'`. The returned tables reported:

| Body | Skyfield DE440s longitude | Horizons DE441 longitude | Skyfield minus Horizons |
|---|---:|---:|---:|
| Sun | 359.7868969347871° | 359.7868837° | +0.0000132347871° (+0.04765 arcsec) |
| Moon | 155.7868969722447° | 155.7868842° | +0.0000127722447° (+0.04598 arcsec) |

Derived elongations (Moon minus Sun, modulo 360 degrees):

- Skyfield DE440s: 156.0000000414576 degrees.
- Horizons DE441, using the displayed longitudes: 156.0000005 degrees.
- Skyfield minus Horizons derived elongation: -0.0000004585424 degrees
  (approximately -0.00165 arcseconds).

The Horizons response explicitly identifies its longitude/latitude columns
as observer-centered IAU76/80 ecliptic-of-date apparent positions including
light-time, gravitational deflection of light and stellar aberration. The
returned longitudes are printed to seven decimal places. The API's displayed
epoch is rounded to 0.0001 second, while the local candidate timestamp
contains microseconds. Therefore, the derived residuals are approximate and
limited by the published output precision and small epoch-rounding difference.

**Interpretation:** at this selected Tithi boundary, the DE440s/Skyfield and
DE441/Horizons results agree very closely in both individual longitudes and
derived elongation. This is a useful boundary-focused independent
cross-check, but not a complete accuracy certification. It does not isolate
ephemeris differences from coordinate-frame/apparent-correction differences,
and it is one epoch only. The near-zero derived elongation residual should
not be interpreted as proof that all implementation conventions are
identical.

### Evidence and remaining work

- The developer-provided raw Horizons responses for Sun and Moon are the
  recorded evidence for this comparison; preserve them with the project
  validation artifacts if the team archives test fixtures.
- Repeat at multiple epochs, including a different season and a boundary
  near the 0/360-degree wrap.
- Where supported, compare against the same ephemeris (DE440/DE440s) and
  explicitly align the apparent-position frame and correction definitions.
- Record tolerances that account for Horizons output precision and epoch
  rounding.
- Do not infer sidereal longitudes or approve an ayanamsha from this test.

This preliminary boundary cross-check does not change the validation gates
in Section 6, approve the calculation convention profile, or permit live
Panchang API activation. The endpoint remains fail-closed.


## 12. 0°/360° wraparound Tithi-boundary cross-check against JPL Horizons

**Candidate boundary epoch from the local Skyfield finder:** 2027-04-06
23:51:09.744873 UTC  
**Horizons table epoch displayed:** 2027-04-06 23:51:09.7450 UT  
**Observer:** geocenter, `CENTER='500@399'`  
**Targets:** Sun (10) and Moon (301), queried separately  
**Horizons ephemeris source:** DE441  
**Local Skyfield kernel:** DE440s  
**Horizons quantity:** 31 (observer-centered apparent ecliptic longitude
and latitude), angle format degrees, CSV output.

The developer queried both bodies at the same discrete time-list epoch with
`EPHEM_TYPE='OBSERVER'`, `CENTER='500@399'`, `QUANTITIES='31'`,
`ANG_FORMAT='DEG'`, `EXTRA_PREC='YES'` and `CSV_FORMAT='YES'`.
Horizons displayed the requested epoch rounded to 0.0001 second.

| Body | Skyfield DE440s longitude | Horizons DE441 longitude | Skyfield minus Horizons |
|---|---:|---:|---:|
| Sun | 16.95181866688865° | 16.9518052° | +0.00001346688865° (+0.04848 arcsec) |
| Moon | 16.951819993397873° | 16.9518077° | +0.000012293397873° (+0.04426 arcsec) |

Derived elongations, calculated as (Moon longitude - Sun longitude)
modulo 360 degrees:

- Skyfield DE440s: 0.000001326509224 degrees
  (approximately 0.004775 arcseconds).
- Horizons DE441, using the displayed rounded longitudes:
  0.0000025 degrees (0.009 arcseconds).
- Skyfield minus Horizons derived elongation:
  -0.000001173490776 degrees (approximately -0.0042246 arcseconds).

This comparison exercises the 360-degree-to-zero-degree wraparound: the
finder starts in Tithi 30, targets 0 degrees, and returns an estimate whose
elongation is just above zero; the Tithi function classifies the estimate as
Tithi 1. Horizons' rounded longitudes also yield a small positive elongation
just above zero.

**Interpretation and limitations:** the individual longitude residuals are
about 0.04–0.05 arcseconds, consistent in scale with the earlier
boundary-focused comparison. The derived elongation residual is also small.
However, Horizons prints longitude to seven decimal places and rounds the
epoch to 0.0001 second, while the local candidate contains microseconds.
The displayed Horizons elongation is therefore a derived value with limited
precision, not a full-precision boundary determination. The systems use
DE440s and DE441 respectively, and the exact equivalence of their apparent
ecliptic frame/correction models has not been established. This is
encouraging independent evidence that the implementation handles the
angular wrap correctly; it is not a complete accuracy certification or a
proof of identical conventions.

### Remaining validation

- Repeat at additional epochs and boundary phases, including a different
  season and non-wraparound boundaries.
- Where possible, compare with the same ephemeris and align frame and
  apparent-correction definitions.
- Preserve the full Horizons requests and raw responses with archived
  validation fixtures.
- Define tolerances that explicitly account for Horizons display precision
  and epoch rounding.
- Keep sidereal conversion, ayanamsha approval and live API activation
  separate from this tropical longitude/Tithi wraparound test.

This result does not close the validation gates in Section 6. The
Panchang endpoint remains fail-closed pending convention-profile approval
and the remaining provider validation work.


## 13. June 2027 Tithi-boundary cross-check against JPL Horizons

**Candidate boundary epoch from local Skyfield finder:** 2027-06-22
07:37:44.300537 UTC  
**Horizons table epoch displayed:** 2027-06-22 07:37:44.3010 UT  
**Observer:** geocenter, `CENTER='500@399'`  
**Targets:** Sun (10) and Moon (301), queried separately  
**Horizons ephemeris source:** DE441  
**Local Skyfield kernel:** DE440s  
**Horizons quantity:** 31 (observer-centered apparent ecliptic longitude
and latitude), angle format degrees, CSV output.

The developer queried both bodies at the same discrete time-list epoch with
`EPHEM_TYPE='OBSERVER'`, `CENTER='500@399'`, `QUANTITIES='31'`,
`ANG_FORMAT='DEG'`, `EXTRA_PREC='YES'` and `CSV_FORMAT='YES'`.
Horizons displayed the requested epoch rounded to 0.0001 second.

| Body | Skyfield DE440s longitude | Horizons DE441 longitude | Skyfield minus Horizons |
|---|---:|---:|---:|
| Sun | 90.6935356137196° | 90.6935232° | +0.0000124137196° (+0.04469 arcsec) |
| Moon | 306.6935378819071° | 306.6935258° | +0.0000120819071° (+0.04349 arcsec) |

Derived elongations, calculated as (Moon longitude - Sun longitude)
modulo 360 degrees:

- Skyfield DE440s: 216.0000022681875 degrees.
- Horizons DE441, using the displayed rounded longitudes: 216.0000026
  degrees.
- Horizons minus Skyfield derived elongation: +0.0000003318125 degrees
  (approximately +0.001195 arcseconds).

The candidate starts in Tithi 18 and targets the 216-degree boundary. The
local finder estimates an elongation just above 216 degrees and classifies
the instant as Tithi 19. The Horizons displayed longitudes also yield an
elongation just above 216 degrees.

**Interpretation and limitations:** the individual longitude residuals are
approximately 0.04–0.045 arcseconds, consistent in scale with the earlier
March and April comparisons. The derived elongation residual is about
0.0012 arcseconds using the rounded Horizons values. Horizons prints
longitude to seven decimal places and rounds the epoch to 0.0001 second,
while the local candidate contains microseconds. These residuals are
therefore approximate. The comparison also remains DE440s versus DE441,
and exact equivalence of apparent-position frame/correction models has not
been established. This is a third encouraging cross-check at a
non-wraparound boundary in a different season, not a complete accuracy
certification.

### Validation status after three boundary-focused comparisons

Three developer-run candidate epochs have now been compared with JPL
Horizons: the 156-degree boundary in March 2027, the 0/360-degree
wraparound in April 2027, and the 216-degree boundary in June 2027. Across
these samples, displayed individual longitude differences are around
0.04–0.05 arcseconds, and derived elongations agree closely at the
reported precision.

This is useful preliminary evidence for the Skyfield provider's
geocentric apparent Sun/Moon longitude calculations and Tithi boundary
handling. It is not a statistically broad validation set, does not isolate
ephemeris differences from frame/correction differences, and does not
establish accuracy over the full proposed date range. Preserve the raw
Horizons requests/responses with validation fixtures and define explicit
acceptance tolerances before treating these as automated reference tests.

The Section 6 validation gates remain open. No ayanamsha or convention
profile is approved by these tropical-longitude comparisons, and the
Panchang API remains fail-closed.

## 14. Automated Tithi boundary and Horizons regression checks

The validation tests now include two layers:

1. Pure angular tests in `backend/tests/test_panchang_calculations.py`
   cover values immediately before, at and after a regular 12-degree
   boundary and the 360-degree/0-degree cycle boundary. These tests require
   no ephemeris file.
2. `backend/tests/test_horizons_reference.py` compares the Skyfield
   provider against archived JPL Horizons longitude values at the three
   candidate epochs recorded in Sections 11–13.

The machine-readable comparison values are stored in
`backend/tests/fixtures/jpl_horizons_tithi_boundaries.json`. The fixture
records the reported DE441 source, geocentric center, displayed precision,
candidate epochs and a 0.1-arcsecond per-longitude comparison threshold.
That threshold is an empirical regression envelope based on the three
observed comparisons; it is not an official JPL tolerance or a formal
accuracy claim.

The fixture values are transcribed from the comparison results recorded in
this document. The original complete Horizons request/response payloads
have not yet been committed as raw artifacts. Therefore the fixture is an
archived comparison record with provenance notes, not a substitute for
preserving the original source payloads.

### Running the pure tests

From `backend/`:

```powershell
pytest -q
```

The pure Tithi tests run without DE440s. The Horizons integration tests are
skipped unless `IKS_DE440S_PATH` points to a local `de440s.bsp` file.

### Enabling the optional DE440s/Horizons comparisons

From `backend/` in PowerShell:

```powershell
$env:IKS_DE440S_PATH = (Resolve-Path "data/ephemeris/de440s.bsp").Path
python -m pytest -q tests/test_horizons_reference.py
```

The test loads only the local kernel and does not download ephemeris data.
It checks the absolute circular difference of each provider longitude from
the corresponding displayed Horizons value against 0.1 arcseconds.

The three tests compare positions at the same recorded candidate epochs.
They do not independently solve for the boundary instant using Horizons;
the candidate epoch itself was found by the Skyfield diagnostic. The
cross-check therefore validates sampled positions at those epochs, not the
independent timing of the Tithi transitions.

### CI and acceptance limitations

No GitHub Actions workflow or automated ephemeris provisioning has been
added in this change. The regular test suite can run in CI without a kernel;
the three provider/reference comparisons require a separately provisioned
DE440s file and an explicit `IKS_DE440S_PATH`. Do not add automatic kernel
downloads to the test or application process.

The three reference comparisons remain preliminary because Horizons
reported DE441 while the local provider used DE440s, the displayed
longitudes are rounded to seven decimal places, the displayed epochs are
rounded to 0.0001 second, and exact apparent-frame/correction equivalence
has not been established. The 0.1-arcsecond threshold must be revisited if
the reference setup changes or better-aligned machine-readable reference
data becomes available.

These tests do not approve Lahiri/IAE 1985, any sidereal conversion,
the versioned Panchang convention profile, or live API integration. The
Panchang endpoint remains fail-closed.


### Provider boundary hardening

The provider-neutral dataclasses now enforce the invariants stated in their
docstrings: UTC-aware zero-offset datetimes, finite tropical longitudes in
[0, 360), and strictly ordered sunrise, sunset and next-sunrise events.
The Skyfield adapter no longer converts every unexpected calculation
exception into an ephemeris-coverage error; unexpected defects remain
visible with their original exception type and traceback.

The sunrise provider tests use a controlled event-search double to exercise
local-date windows, UTC date rollover, a daylight-saving transition,
coordinate/timezone validation, no-event propagation and the configured
-0.8333333333333334-degree horizon threshold. These tests validate provider
orchestration and input handling, not the physical accuracy of Skyfield's
solar-event search. A real-kernel sunrise regression suite and polar-region
reference comparisons remain outstanding.

### Kernel provenance gate

The adapter currently loads a local file named `de440s.bsp`; filename
validation is not cryptographic identity verification. No official,
independently verified DE440s checksum or signed provenance manifest is
committed in this change. Do not treat the filename check as proof that the
kernel is authentic or uncorrupted. Before production use, the deployment
process must pin and verify an authoritative checksum and record the
kernel's embedded target and coverage metadata. The locally observed hash
must not be promoted to an official expected checksum without independent
verification.


## 15. Local v1 sunrise convention approval (2026-12-22)

The project lead explicitly approved the following local v1 sunrise
convention on 2026-12-22:

- **Definition:** standard apparent upper-limb sunrise, represented by the
  Sun's apparent centre at -0.8333333333333334 degrees altitude.
- **Rationale:** approximately 34 arcminutes of average atmospheric horizon
  refraction plus 16 arcminutes of solar semidiameter (50 arcminutes total).
- **Observer assumptions:** sea level; no elevation correction; flat,
  unobstructed horizon; no terrain/building obstruction model.
- **Location/time:** WGS84 latitude and longitude with an explicit IANA
  timezone; independently constructed local civil-date windows.
- **Day assignment:** the local Gregorian date on which the selected sunrise
  occurs; the active Panchang day is [sunrise, next sunrise).
- **Failure policy:** missing sunrise/sunset, polar no-event, unsupported
  ephemeris coverage, invalid chronology, or ambiguous interval fails closed.

This approval applies to the app's location-specific local v1 convention.
It does not claim that all Indian Panchang traditions use the same definition.
It does not approve an ayanamsha, sidereal conversion, month system, festival
rules, or successful API activation.

Before production activation, the project must still complete real-kernel
sunrise tests, independent sunrise/sunset reference comparisons, authoritative
DE440s provenance/checksum verification, reproducible dependency pinning,
and tests confirming that the approved configuration is the one actually
used. The API remains fail-closed until those validation gates and the
remaining calculation-profile decisions are complete.
