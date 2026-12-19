const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export class PanchangApiError extends Error {
  constructor({ status, code, message, details }) {
    super(message || "The Panchang service returned an error.");
    this.name = "PanchangApiError";
    this.status = status;
    this.code = code || "API_ERROR";
    this.details = details ?? null;
  }
}

function zonedParts(instant, timezone) {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: timezone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
  }).formatToParts(instant);
  return Object.fromEntries(parts.filter((part) => part.type !== "literal").map(({ type, value }) => [type, value]));
}

function formatOffset(minutes) {
  const sign = minutes < 0 ? "-" : "+";
  const absolute = Math.abs(minutes);
  return `${sign}${String(Math.floor(absolute / 60)).padStart(2, "0")}:${String(absolute % 60).padStart(2, "0")}`;
}

function timestampForZone(instant, timezone, parts) {
  const localAsUtc = Date.UTC(+parts.year, +parts.month - 1, +parts.day, +parts.hour, +parts.minute, +parts.second);
  const offsetMinutes = Math.round((localAsUtc - instant.getTime()) / 60000);
  const milliseconds = String(instant.getUTCMilliseconds()).padStart(3, "0");
  return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}:${parts.second}.${milliseconds}${formatOffset(offsetMinutes)}`;
}

export async function getPanchangForNow({ location, timezone, signal }) {
  if (!location || !Number.isFinite(Number(location.lat)) || !Number.isFinite(Number(location.lon))) {
    throw new PanchangApiError({ code: "LOCATION_REQUIRED", message: "Choose a location with valid coordinates to request Panchang." });
  }
  if (!timezone) {
    throw new PanchangApiError({ code: "TIMEZONE_REQUIRED", message: "Set the selected location’s IANA time zone before requesting Panchang." });
  }

  const now = new Date();
  const local = zonedParts(now, timezone);
  const params = new URLSearchParams({
    date: `${local.year}-${local.month}-${local.day}`,
    latitude: String(location.lat),
    longitude: String(location.lon),
    timezone,
    at: timestampForZone(now, timezone, local),
  });
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/v1/panchang?${params}`, {
      headers: { Accept: "application/json" },
      signal,
    });
  } catch (error) {
    if (error.name === "AbortError") throw error;
    throw new PanchangApiError({ code: "API_UNAVAILABLE", message: `Could not reach the Panchang API at ${API_BASE_URL}.` });
  }

  let payload;
  try {
    payload = await response.json();
  } catch {
    throw new PanchangApiError({ status: response.status, code: "INVALID_API_RESPONSE", message: "The Panchang API returned a response that was not valid JSON." });
  }

  if (!response.ok) {
    const error = payload?.error;
    throw new PanchangApiError({ status: response.status, code: error?.code, message: error?.message, details: error?.details });
  }
  if (payload?.contract_version !== "v1") {
    throw new PanchangApiError({ status: response.status, code: "UNSUPPORTED_CONTRACT_VERSION", message: "The Panchang API response is not contract version v1." });
  }
  return payload;
}
