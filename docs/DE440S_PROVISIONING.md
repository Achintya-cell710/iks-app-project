# DE440s ephemeris provisioning

The application must never download ephemeris data at import time or during an API request.

## Provisioning requirements

1. Obtain the JPL DE440s BSP file from the official JPL Solar System Dynamics distribution.
2. Record the exact download URL, retrieval date, file size, and the official or independently authenticated SHA-256 digest in the deployment's controlled configuration record.
3. Place the file in a read-only data directory accessible to the backend, named exactly `de440s.bsp`.
4. Supply the independently verified digest to `SkyfieldAstronomyProvider.from_file(path, expected_sha256)`.
5. The provider hashes the local file before loading and refuses to load it if the digest is absent, malformed, or mismatched.
6. Do not copy an unverified developer-local hash into production configuration. The prior local hash recorded in the astronomy research notes is not authenticated and must not be treated as a trusted checksum.
7. Keep the ephemeris outside the Git repository and APK bundle. Provision it separately for each backend environment.
8. Record the provider version, kernel identifier, digest, and coordinate convention in calculation provenance.

## Operational policy

- No automatic fallback to another kernel.
- No network access from request handlers for ephemeris acquisition.
- Missing file, digest mismatch, unsupported dates, or missing solar events must produce typed unavailable errors.
- The API remains fail-closed until the calculation convention profile is approved and reference validation is complete.

## Official source

JPL Solar System Dynamics — DE440/DE441 documentation and ephemeris distribution:
https://ssd.jpl.nasa.gov/doc/de440_de441.html
