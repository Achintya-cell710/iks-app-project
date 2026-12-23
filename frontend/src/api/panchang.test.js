import test from "node:test";
import assert from "node:assert/strict";
import { getPanchangForNow, mapPanchangResponse, PanchangApiError } from "./panchang.js";

const location = { lat: 18.52, lon: 73.86, timezone: "Asia/Kolkata" };
const now = new Date("2026-12-19T12:30:00.000Z");

test("requests the server-resolved current sunrise day with an explicit local offset", async () => {
  let requestedUrl;
  await getPanchangForNow({ location, timezone: location.timezone, now, apiBaseUrl: "https://panchang.example.test", fetchImpl: async url => {
    requestedUrl = new URL(url);
    return { ok: true, status: 200, json: async () => ({ contract_version: "v1" }) };
  }});
  assert.equal(requestedUrl.pathname, "/api/v1/panchang/current");
  assert.equal(requestedUrl.searchParams.get("timezone"), "Asia/Kolkata");
  assert.equal(requestedUrl.searchParams.get("at"), "2026-12-19T18:00:00.000+05:30");
  assert.equal(requestedUrl.searchParams.get("latitude"), "18.52");
  assert.equal(requestedUrl.searchParams.get("longitude"), "73.86");
  assert.equal(requestedUrl.searchParams.has("date"), false);
});

test("rejects an invalid location timezone", async () => {
  await assert.rejects(getPanchangForNow({ location, timezone: "Mars/Olympus", now }), error => error instanceof PanchangApiError && error.code === "INVALID_TIMEZONE");
});

test("rejects missing location without making a request", async () => {
  await assert.rejects(getPanchangForNow({ location: null, timezone: "Asia/Kolkata", now, fetchImpl: () => assert.fail("must not make a request") }), error => error instanceof PanchangApiError && error.code === "LOCATION_REQUIRED");
});

test("preserves the API error envelope", async () => {
  await assert.rejects(getPanchangForNow({ location, timezone: location.timezone, now, apiBaseUrl: "https://panchang.example.test", fetchImpl: async () => ({ ok: false, status: 503, json: async () => ({ error: { code: "ASTRONOMY_PROVIDER_UNAVAILABLE", message: "No local kernel" } }) }) }), error => error instanceof PanchangApiError && error.status === 503 && error.code === "ASTRONOMY_PROVIDER_UNAVAILABLE");
});

test("maps Current and Udaya response values independently", () => {
  const mapped = mapPanchangResponse({ date: "2026-12-19", current: { tithi: { name: "Ekadashi" }, as_of: "2026-12-19T18:00:00+05:30" }, udaya: { tithi: { name: "Dashami" } }, warnings: [{ code: "PARTIAL_DATA", message: "Some values are unavailable." }] });
  assert.equal(mapped.current.tithi.name, "Ekadashi");
  assert.equal(mapped.udaya.tithi.name, "Dashami");
  assert.equal(mapped.warnings[0].code, "PARTIAL_DATA");
});


test("fails clearly when a production API endpoint is not configured", async () => {
  await assert.rejects(getPanchangForNow({ location, timezone: location.timezone, now, apiBaseUrl: "", fetchImpl: () => assert.fail("must not call localhost or make a request") }), error => error instanceof PanchangApiError && error.code === "API_BASE_URL_REQUIRED");
});
