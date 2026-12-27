# Independent astronomical validation procedure

## Purpose

Synthetic tests verify angular-boundary search logic. They do not establish the accuracy of ephemeris positions. Before enabling Panchang output, compare the local Skyfield + DE440s provider against NASA/JPL Horizons independently.

## Reference configuration

The opt-in `backend/scripts/validate_horizons.py` requests:
- Target 10 (Sun) and 301 (Moon)
- Geocentric observer centre `500@399`
- Observer ephemeris quantity 31 (apparent ecliptic longitude/latitude, ecliptic of date)
- Five epochs distributed across the year 2026–2027

JPL documents the Horizons API and its observer quantities. Quantity 31 is defined in the Horizons manual as observer ecliptic longitude/latitude in the IAU76/80 ecliptic-of-date frame. Skyfield documents apparent positions and ecliptic-frame conversion. The two must be compared with matching frame and apparent/geocentric semantics; a frame mismatch must be investigated rather than hidden by loosening tolerances.

## Run

1. Provision the official JPL NAIF `de440s.bsp` kernel outside the application.
2. Verify the kernel SHA-256 against an independently authenticated manifest. Do not trust a hash computed from the same downloaded file as proof of authenticity.
3. From `backend/`, run:

```bash
python scripts/validate_horizons.py data/ephemeris/de440s.bsp --sha256 <trusted-sha256>
```

4. Archive the JSON output, request parameters, retrieval date, kernel digest, Skyfield version and Python version.
5. Investigate any comparison exceeding the default 5 arcsecond tolerance. Do not silently increase tolerance or change the coordinate frame to force a pass.

## Current status

- Harness added; not yet executed against a provisioned kernel.
- No reference output is committed as if it had been measured.
- This is an independent validation tool, not a substitute for approved IMD convention fixtures.
- Horizons ecliptic-of-date values may not exactly match a Skyfield frame unless frame definitions are aligned. A discrepancy is a diagnostic signal, not necessarily an ephemeris defect.

## Sources

- NASA/JPL Horizons API documentation: https://ssd-api.jpl.nasa.gov/doc/horizons.html
- NASA/JPL Horizons manual: https://ssd.jpl.nasa.gov/horizons/manual.html
- Skyfield examples and ecliptic-frame usage: https://rhodesmill.org/skyfield/examples.html
- Skyfield apparent-position definition: https://rhodesmill.org/skyfield/api-position.html
- JPL DE440/DE441 documentation: https://ssd.jpl.nasa.gov/doc/de440_de441.html
