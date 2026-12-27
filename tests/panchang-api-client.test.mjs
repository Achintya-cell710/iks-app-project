import test from "node:test";
import assert from "node:assert/strict";
import { getPanchang, getPanchangPreview, PanchangApiError } from "../assets/panchang-api-client.js";

const baseUrl = "https://api.example.test/";
const request = {
  date: "2027-01-01", latitude: 18.52, longitude: 73.85,
  timezone: "Asia/Kolkata", at: "2027-01-01T17:30:00+05:30"
};
function fakeFetch(status, body) {
  return async (url, options) => ({
    ok: status >= 200 && status < 300, status,
    json: async () => body, url: String(url), options
  });
}

test("production client builds a versioned API URL and passes query values", async () => {
  let requested;
  const result = await getPanchang({ baseUrl, request, fetchImpl: async (url, options) => {
    requested = { url: new URL(url), options };
    return { ok: true, status: 200, json: async () => ({ contract_version: "v1" }) };
  }});
  assert.equal(requested.url.pathname, "/api/v1/panchang");
  assert.equal(requested.url.searchParams.get("timezone"), "Asia/Kolkata");
  assert.equal(requested.url.searchParams.get("at"), request.at);
  assert.equal(requested.options.headers.Accept, "application/json");
  assert.equal(result.contract_version, "v1");
});

test("preview client requires explicit ayanamsha and uses isolated preview path", async () => {
  await assert.rejects(getPanchangPreview({ baseUrl, request, fetchImpl: fakeFetch(200, {}) }), TypeError);
  let requested;
  await getPanchangPreview({ baseUrl, request: { ...request, ayanamsha_deg: 24 }, fetchImpl: async url => {
    requested = new URL(url); return { ok: true, status: 200, json: async () => ({ preview: true }) };
  }});
  assert.equal(requested.pathname, "/api/v1/panchang/preview");
  assert.equal(requested.searchParams.get("ayanamsha_deg"), "24");
});

test("rejects impossible dates, invalid coordinates and unknown timezones", async () => {
  await assert.rejects(getPanchang({ baseUrl, request: { ...request, date: "2027-02-30" } }), TypeError);
  await assert.rejects(getPanchang({ baseUrl, request: { ...request, latitude: 91 } }), TypeError);
  await assert.rejects(getPanchang({ baseUrl, request: { ...request, timezone: "Mars/Olympus" } }), TypeError);
});

test("rejects timestamp offsets that disagree with IANA timezone", async () => {
  await assert.rejects(getPanchang({ baseUrl, request: { ...request, at: "2027-01-01T17:30:00Z" } }), TypeError);
});

test("preserves structured API error envelope", async () => {
  await assert.rejects(getPanchang({ baseUrl, request, fetchImpl: fakeFetch(409, {
    error: { code: "CONVENTION_NOT_APPROVED", message: "No approved profile.", details: { profiles: [] } }
  }) }), error => error instanceof PanchangApiError && error.status === 409 &&
    error.code === "CONVENTION_NOT_APPROVED" && error.details.profiles.length === 0);
});

test("rejects invalid JSON and network failures with explicit errors", async () => {
  await assert.rejects(getPanchang({ baseUrl, request, fetchImpl: async () => ({
    ok: true, status: 200, json: async () => { throw new Error("bad json"); }
  }) }), error => error instanceof PanchangApiError && error.code === "INVALID_API_RESPONSE");
  await assert.rejects(getPanchang({ baseUrl, request, fetchImpl: async () => { throw new Error("offline"); } }),
    /offline/);
});
