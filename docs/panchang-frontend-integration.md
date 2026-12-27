# Frontend Panchang API client

The isolated ES module at `assets/panchang-api-client.js` provides `getPanchang()`, `getPanchangPreview()`, and a structured `PanchangApiError`. It validates coordinates, dates and explicit-offset timestamps before making a request, and preserves the API's status/code/message/details on failures.

## Important integration boundary

This module is intentionally **not imported by `index.html`**. The current website's visual and data baseline remains unchanged while the production Panchang API has no approved convention profile. Do not wire preview output into Today, Calendar, Grahas or Utsav screens. Preview is only for engineering checks and carries an unapproved status.

When scientific approval is complete, connect `getPanchang()` to the selected location/date state, render only approved production responses, and handle 400/404/409/503 errors explicitly. Never silently substitute cached, preview, nearby-city or other-region values.

## Example (future integration)

```js
import { getPanchang, PanchangApiError } from "./assets/panchang-api-client.js";
try {
  const result = await getPanchang({
    baseUrl: API_BASE_URL,
    request: { date, latitude, longitude, timezone, at },
  });
  // Render only after the response convention status is approved.
} catch (error) {
  if (error instanceof PanchangApiError) {
    // Show an explicit unavailable/error state; do not invent Panchang values.
  }
}
```
