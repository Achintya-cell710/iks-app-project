import test from "node:test";
import assert from "node:assert/strict";
import { getPanchangForNow, mapPanchangResponse, PanchangApiError } from "./panchang.js";

const location = { lat: 18.52, lon: 73.86, timezone: "Asia/Kolkata" };
const now = new Date("2026-12-19T12:30:00.000Z");

test("builds a request with explicit sunrise date and location offset", async () => {
  let requestedUrl;
  await getPanchangForNow({
    location,
    timezone: location.timezone,
    panchangDate: "2026-12-19",
    now,
    fetchImpl: async (url) => {
      requestedUrl = new URL(url);
      return { ok: true, status: 200, json: async () => ({ contract_version: "v1" }) };
    },
  });

  assert.equal(requestedUrl.searchParams.get("date"), "2026-12-19");
  assert.equal(requestedUrl.searchParams.get("timezone"), "Asia/Kolkata");
  assert.equal(requestedUrl.searchParams.get("at"), "2026-12-19T18:00:00.000+05:30");
  assert.equal(requestedUrl.searchParams.get("latitude"), "18.52");
  assert.equal(requestedUrl.searchParams.get("longitude"), "73.86");
});

test("does not guess the sunrise-based date when it is unavailable", async () => {
  await assert.rejects(
    getPanchangForNow({ location, timezone: location.timezone, now, fetchImpl: () => assert.fail("must not make a request") }),
    (error) => error instanceof PanchangApiError && error.code === "PANCHANG_DATE_UNAVAILABLE",
  );
});

test("rejects an invalid location timezone", async () => {
  await assert.rejects(
    getPanchangForNow({ location, timezone: "Mars/Olympus", panchangDate: "2026-12-19", now }),
    (error) => error instanceof PanchangApiError && error.code === "INVALID_TIMEZONE",
  );
});

test("preserves the API's 409 error envelope", async () => {
  await assert.rejects(
    getPanchangForNow({
      location,
      timezone: location.timezone,
      panchangDate: "2026-12-19",
      now,
      fetchImpl: async () => ({ ok: false, status: 409, json: async () => ({ error: { code: "CONVENTION_NOT_APPROVED", message: "No approved convention" } }) }),
    }),
    (error) => error instanceof PanchangApiError && error.status === 409 && error.code === "CONVENTION_NOT_APPROVED",
  );
});

test("maps Current and Udaya response values independently", () => {
  const mapped = mapPanchangResponse({
    date: "2026-12-19",
    current: { tithi: { name: "Ekadashi" }, as_of: "2026-12-19T18:00:00+05:30" },
    udaya: { tithi: { name: "Dashami" } },
    warnings: [{ code: "PARTIAL_DATA", message: "Some values are unavailable." }],
  });
  assert.equal(mapped.current.tithi.name, "Ekadashi");
  assert.equal(mapped.udaya.tithi.name, "Dashami");
  assert.equal(mapped.warnings[0].code, "PARTIAL_DATA");
});
