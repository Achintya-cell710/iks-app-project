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
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(date))) throw new TypeError("date must use YYYY-MM-DD");
  if (!Number.isFinite(latitude) || latitude < -90 || latitude > 90) throw new TypeError("latitude must be between -90 and 90");
  if (!Number.isFinite(longitude) || longitude < -180 || longitude > 180) throw new TypeError("longitude must be between -180 and 180");
  if (typeof timezone !== "string" || !timezone.trim()) throw new TypeError("timezone must be an IANA timezone name");
  if (typeof at !== "string" || !/(Z|[+-]\d{2}:\d{2})$/.test(at) || Number.isNaN(Date.parse(at))) {
    throw new TypeError("at must be an ISO-8601 timestamp with an explicit UTC offset");
  }
  if (preview && !Number.isFinite(input.ayanamsha_deg)) throw new TypeError("preview requires an explicit finite ayanamsha_deg");
}

async function requestJson(url, fetchImpl) {
  const response = await fetchImpl(url, { headers: { Accept: "application/json" } });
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
