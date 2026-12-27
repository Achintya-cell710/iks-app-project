# Independent astronomical validation procedure

Synthetic tests verify angular-boundary search logic, not ephemeris accuracy. Before enabling Panchang output, compare the local Skyfield + DE440s provider against NASA/JPL Horizons independently.

## Reference configuration
The opt-in `backend/scripts/validate_horizons.py` requests target 10 (Sun) and 301 (Moon), geocentric observer centre `500@399`, observer quantity 31 (apparent ecliptic longitude/latitude, ecliptic of date), and five epochs distributed across 2026–2027.

JPL documents the Horizons API and observer quantities. Quantity 31 is the observer ecliptic longitude/latitude in the IAU76/80 ecliptic-of-date frame. Skyfield documents apparent positions and ecliptic-frame conversion. A frame mismatch must be investigated, not hidden by loosening tolerances.

## Run
1. Provision official JPL NAIF `de440s.bsp` outside the application.
2. Verify its SHA-256 against an independently authenticated manifest. A hash computed from the same downloaded file is not proof of authenticity.
3. From `backend/`, run:

```bash
python scripts/validate_horizons.py data/ephemeris/de440s.bsp --sha256 <trusted-sha256>
```

4. Archive JSON output, Horizons parameters, retrieval date, kernel digest, Skyfield version and Python version.
5. Investigate every result above the default 5 arcsecond tolerance. Do not silently raise tolerance.

## Current status
- Harness committed for review; not executed against a provisioned kernel.
- No fabricated reference output is committed.
- This is not a substitute for approved IMD convention fixtures.
- Horizons and Skyfield frame definitions must be verified to match before interpreting a discrepancy as ephemeris error.

## Sources
- NASA/JPL Horizons API: https://ssd-api.jpl.nasa.gov/doc/horizons.html
- NASA/JPL Horizons manual: https://ssd.jpl.nasa.gov/horizons/manual.html
- Skyfield ecliptic-frame example: https://rhodesmill.org/skyfield/examples.html
- Skyfield apparent-position definition: https://rhodesmill.org/skyfield/api-position.html
- JPL DE440/DE441: https://ssd.jpl.nasa.gov/doc/de440_de441.html
