# Rahu Kaal sunrise/sunset validation

## Purpose

Before treating the Rahu Kaal preview as dependable, compare the backend's
Skyfield + locally provisioned JPL DE440s sunrise and sunset instants with an
independent published reference. The comparison is deliberately separate from
the weekday-to-eighth Rahu Kaal arithmetic.

## Reference and event convention

The reference is the US Naval Observatory (USNO) Astronomical Applications
Department **Complete Sun and Moon Data for One Day** API:

- Endpoint: `https://aa.usno.navy.mil/api/rstt/oneday`
- API documentation: https://aa.usno.navy.mil/data/api
- Rise/set definitions: https://aa.usno.navy.mil/faq/RST_defs

USNO documents sunrise/sunset as the instant when the geometric zenith distance
of the Sun's centre is 90.8333 degrees (50 arcminutes below a horizontal plane).
This convention approximates the apparent upper solar limb touching an
unobstructed sea-level horizon by including average solar semidiameter and
standard atmospheric refraction.

The Skyfield adapter currently uses `SUNRISE_HORIZON_DEGREES = -0.833333...`.
That is nominally the same standard convention. The comparison is meaningful
only when the observer height and horizon assumptions are aligned. The harness
uses the USNO default/sea-level location and does not model local buildings,
mountains, pressure, temperature, or unusual refraction.

USNO returns local event times at minute resolution and its API time-zone
parameter is an east-positive UT1 offset. The harness resolves the IANA timezone
for each requested date and supplies its applicable offset. For the selected
Indian cities the offset is +5.5 hours year-round. Small UT1-vs-UTC differences
are below the one-minute reference precision for this test.

## Reproducible sample matrix

The initial matrix covers five Indian cities and four dates near seasonal
turning points in 2027:

- Pune, Mumbai, Delhi, Bengaluru, Chennai
- 20 March, 21 June, 22 September, 21 December

This yields 20 city/date cases and 40 event comparisons (sunrise and sunset).
The default tolerance is 90 seconds because USNO publishes the reference to
the nearest minute. This is a screening threshold, not a declaration of
absolute astronomical accuracy. Review the raw signed differences and the
largest absolute difference, not only the pass/fail total.

## Run

From `backend/`, first provision the exact `de440s.bsp` kernel and obtain its
SHA-256 from an independently authenticated manifest. Do not invent or trust
a checksum copied from an unverified download.

```bash
python -m pip install -r requirements.txt
pytest tests/test_sunrise_sunset_usno_validation.py
python scripts/validate_sunrise_sunset_usno.py data/ephemeris/de440s.bsp --sha256 <trusted-sha256>
```

The script accesses USNO over the network. It does not download the ephemeris.
It fails closed on API errors, missing/duplicate solar events, invalid event
ordering, or any comparison outside the configured tolerance.

## Interpretation and release gate

- Passing this matrix supports agreement with the USNO minute-resolution
  standard-horizon reference for these samples; it does not prove every date,
  location, or atmospheric condition.
- A failed case must be investigated for timezone conversion, event-date
  selection, horizon convention, ephemeris coverage, or implementation defect.
- Expand to monthly samples across a full year and additional latitudes before
  making a broader accuracy claim.
- Keep Rahu Kaal marked preview-only until the solar-event benchmark, Panchang
  day-boundary convention, and independent traditional-convention review are
  all approved.
- Do not wire the provider into the production frontend or remove preview
  language as part of this validation task.

## Known comparison limits

USNO is an independent computational reference, not a direct observation.
Both implementations use a conventional apparent sunrise/sunset horizon.
Agreement does not establish local visible-horizon timing at elevated or
obstructed sites. This benchmark validates the sunrise/sunset input stage only;
it does not independently validate the weekday segment mapping or the
religious/traditional acceptability of the Rahu Kaal convention.
