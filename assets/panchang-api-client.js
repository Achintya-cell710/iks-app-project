/**
 * Thin client for the versioned Panchang API.
 *
 * Intentionally not imported by index.html: the existing website baseline
 * remains unchanged until a convention profile passes scientific approval.
 * Preview calls are opt-in and are never used as a production fallback.
 */
export class PanchangApiError extends Error {
  constructor(status, code, message, details = {}) {
    super(message);
    this.name = "PanchangApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

function validateRequest(input, preview = false) {
  if (!input || typeof input !== "object") throw new TypeError("Panchang request must be an object");
  const { date, latitude, longitude, timezone, at } = input;
  if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(String(date)) ||
      Number.isNaN(Date.parse(date + "T00:00:00Z")) ||
      new Date(date + "T00:00:00Z").toISOString().slice(0, 10) !== date) {
    throw new TypeError("date must be a real calendar date in YYYY-MM-DD format");
  }
  if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) throw new TypeError("latitude must be between -90 and 90");
  if (!Number.isFinite(longitude) || longitude < -180 || longitude > 180) throw new TypeError("longitude must be between -180 and 180");
  if (typeof timezone !== "string" || !timezone.trim()) throw new TypeError("timezone must be an IANA timezone name");
  try { new Intl.DateTimeFormat("en", { timeZone: timezone }); }
  catch { throw new TypeError("timezone must be a valid IANA timezone name"); }
  if (typeof at !== "string" || !/(Z|[+-]\d{2}:\d{2})$/.test(at) || Number.isNaN(Date.parse(at))) {
    throw new TypeError("at must be an ISO-8601 timestamp with an explicit UTC offset");
  }
  const instant = new Date(at);
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone: timezone, timeZoneName: "longOffset", hour: "2-digit"
  }).formatToParts(instant);
  const zoneOffset = parts.find(part => part.type === "timeZoneName")?.value;
  if (zoneOffset && zoneOffset !== "GMT" && zoneOffset !== "GMT" + at.slice(-6)) {
    const supplied = at.slice(-6);
    const normalized = zoneOffset.replace("GMT", "");
    const expected = normalized === "" ? "+00:00" : normalized;
    if (expected !== supplied) throw new TypeError("at offset must match the supplied IANA timezone");
  } else if (zoneOffset === "GMT" && at.slice(-6) !== "+00:00" && at.slice(-6) !== "-00:00") {
    throw new TypeError("at offset must match the supplied IANA timezone");
  }
  if (preview && !Number.isFinite(input.ayanamsha_deg)) throw new TypeError("preview requires an explicit finite ayanamsha_deg");
}

async function requestJson(url, fetchImpl) {
  let response;
  try {
    response = await fetchImpl(url, { headers: { Accept: "application/json" } });
  } catch (cause) {
    throw new PanchangApiError(null, "NETWORK_ERROR", "Could not connect to the Panchang API.", { cause: cause?.message || "network failure" });
  }
  let body;
  try { body = await response.json(); }
  catch { throw new PanchangApiError(response.status, "INVALID_API_RESPONSE", "The Panchang API returned invalid JSON."); }
  if (!response.ok) {
    const error = body?.error || {};
    throw new PanchangApiError(response.status, error.code || "API_ERROR",
      error.message || "The Panchang API request failed.", error.details || {});
  }
  return body;
}

function buildUrl(baseUrl, path, params) {
  const url = new URL(path, baseUrl.endsWith("/") ? baseUrl : baseUrl + "/");
  for (const [key, value] of Object.entries(params)) url.searchParams.set(key, String(value));
  return url;
}

export async function getPanchang({ baseUrl, request, fetchImpl = fetch }) {
  validateRequest(request);
  if (!baseUrl) throw new TypeError("baseUrl is required");
  return requestJson(buildUrl(baseUrl, "api/v1/panchang", request), fetchImpl);
}

export async function getPanchangPreview({ baseUrl, request, fetchImpl = fetch }) {
  validateRequest(request, true);
  if (!baseUrl) throw new TypeError("baseUrl is required");
  return requestJson(buildUrl(baseUrl, "api/v1/panchang/preview", request), fetchImpl);
}
