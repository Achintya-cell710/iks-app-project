# IKS App frontend

This is the local preview for the deployed IKS app.

## What is included

- React with Vite for the browser application.
- The full app from the repository's deployed `main` page, including Today, Sky, Calendar, Grahas, Eras and Learn.
- All six screens and shared navigation are React components: Today, Sky/Nakshatra, Calendar, Grahas/Hora, Eras and Learn.
- Existing location and Panchang detail dialogs are still reused from the deployed HTML copy.
- The Today screen reads Panchang data from the frozen v1 API contract. It keeps Current and Udaya values separate and does not substitute prototype values when the API reports unavailable data.
- Set `VITE_PANCHANG_TIME_ZONE` explicitly for the selected location in `.env.local`; the existing saved location records coordinates but does not yet store an IANA timezone.
- The frozen v1 backend contract intentionally returns `409 CONVENTION_NOT_APPROVED` until a convention is approved. The Today screen reports this and leaves both Tithi values unavailable.
- The v1 daily endpoint does not provide month-calendar or Hora data; those screens are not yet backed by this contract.
- Calendar and Festivals are prototypes and are not integrated with the v1 API. Their tithi highlights and festival dates are illustrative, not authoritative observance dates.
- Hora is a prototype and is not integrated with the v1 API. Its displayed times are illustrative, not authoritative.

## Start the app

1. Install the current Node.js LTS release. Vite 8 needs Node.js 20.19+ or 22.12+.
2. Open a terminal in the `frontend` folder.
3. Run `pnpm install` once to install the app's locked packages.
4. Copy `.env.example` to `.env.local` and explicitly set `VITE_PANCHANG_TIME_ZONE` to the selected location's IANA timezone (for example, `Asia/Kolkata`). Get the timezone from a trusted location setting or source; do not infer it from latitude or longitude. The current location picker saves coordinates but not a timezone, so this setting is required for the API request.
5. Run `pnpm run dev` to start the local preview.
6. Open the local address printed in the terminal (usually http://localhost:5173). If that port is busy, Vite may use 5174 instead.

To make a production build, run `pnpm run build`.

The preview was locally verified with Node.js 24 and pnpm 11.25.0. `pnpm run build` succeeds. The preview source was copied from the deployed app's `main` page (blob `7e77cf7`).

## Project gates

The app still labels its astronomical estimates as prototype values. Its current preview mirrors the deployed interface; this does not connect it to the backend APIs.
