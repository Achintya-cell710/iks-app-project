# Backend deployment preparation

This container packages the FastAPI service only. It does not bundle or download
the JPL ephemeris kernel. A deployment is not ready for Panchang requests until
a verified `de440s.bsp` file is mounted on persistent service storage.

## Build

From the repository root:

```bash
docker build -f backend/Dockerfile -t kaladrishti-api:local ./backend
```

## Required runtime configuration

Mount a pre-provisioned, verified kernel as a read-only file at
`/data/de440s.bsp`, then configure:

- `EPHEMERIS_PATH=/data/de440s.bsp`
- `CORS_ORIGINS=["https://localhost","https://YOUR-WEB-ORIGIN"]`

Replace `https://YOUR-WEB-ORIGIN` with the exact HTTPS origin serving the web
app. Keep `https://localhost` for the Capacitor Android WebView origin. If a
host platform stores list-valued environment variables as JSON, preserve the
brackets and quotes shown above.

The hosting platform must provide persistent storage at `/data` and keep the
kernel available across restarts and redeployments. Do not download the kernel
inside the application container or at application startup. Verify its identity
against an authoritative publisher checksum before provisioning; a local
SHA-256 value alone does not establish publisher provenance.

The app listens on `0.0.0.0` and uses the host-provided `PORT` variable
(defaulting to 8000). Terminate public traffic with HTTPS at the hosting
platform.

## Connect the frontend

Build the frontend with the deployed API origin (no trailing slash):

```bash
cd frontend
VITE_BASE_PATH=/ VITE_API_BASE_URL=https://YOUR-API-ORIGIN pnpm build
```

For the Android workflow, set the GitHub Actions repository variable
`PANCHANG_API_BASE_URL` to the same HTTPS API origin. This variable is injected
at build time; changing it does not change an APK that has already been built.

## Smoke checks

The root route `GET /` confirms that FastAPI started, but it does not prove the
ephemeris kernel loaded. Confirm `GET /docs` is available, then make a current
Panchang request with a valid RFC3339 timestamp and verify that it returns
HTTP 200 rather than `ASTRONOMY_PROVIDER_UNAVAILABLE` or
`ASTRONOMY_CALCULATION_UNAVAILABLE`.

Example request (replace the timestamp with the current time and its correct
`Asia/Kolkata` UTC offset):

```bash
curl -G "https://YOUR-API-ORIGIN/api/v1/panchang/current" \
  --data-urlencode "latitude=18.5204" \
  --data-urlencode "longitude=73.8567" \
  --data-urlencode "timezone=Asia/Kolkata" \
  --data-urlencode "at=YYYY-MM-DDTHH:MM:SS+05:30"
```

## Current data limitations

This API branch intentionally exposes only calculations whose conventions
have been accepted. Nakshatra and Yoga remain unavailable pending an approved
sidereal/ayanamsha convention; Karana remains unavailable pending verified
traditional naming. The Gregorian calendar screen and Shaka date are not
implemented by this endpoint. Deployment does not remove those limitations.

## Release gate

This is deployment preparation only. Do not deploy the draft feature branch
as production. First integrate and review its prerequisite astronomy-provider
and sunrise-resolver changes, provision and verify the ephemeris file, validate
the live endpoint, and then build an APK with the production API URL.
