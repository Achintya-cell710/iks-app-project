# Sunrise-based Panchang-day resolution proposal

**Status:** Design proposal only — not approved for calculation or production use  
**Target:** Additive v1 convenience endpoint; existing `GET /api/v1/panchang` request contract remains unchanged  
**Related:** `backend/app/astronomy/provider.py`, `backend/app/astronomy/skyfield_provider.py`

## 1. Problem

The existing `GET /api/v1/panchang` endpoint requires a `date` identifying the local Gregorian date on which the selected Panchang day's sunrise occurs. The browser cannot safely infer that date from its civil date: before local sunrise, the active sunrise-based Panchang day normally began on the previous local date. The frontend must not calculate sunrise, select an assumed convention, or guess the date.

This proposal places that resolution in the backend and adds a current-moment endpoint. It does not select or approve a sunrise convention, ephemeris, ayanamsha, or Panchang profile.

## 2. Proposed API

Add an additive endpoint:

`GET /api/v1/panchang/current`

Required query parameters:

| Parameter | Type | Meaning |
|---|---|---|
| `latitude` | finite number | WGS84 geodetic latitude in decimal degrees, -90 to 90 |
| `longitude` | finite number | WGS84 geodetic longitude in decimal degrees, -180 to 180 |
| `timezone` | string | IANA timezone identifier |
| `at` | string | RFC 3339 timestamp with an explicit numeric UTC offset; uppercase `Z` is also accepted as UTC |

Optional:

| Parameter | Type | Meaning |
|---|---|---|
| `profile_id` | string | Explicit convention profile; no implicit default until one is approved |

The endpoint returns the existing `PanchangResponse` v1 schema. Its `date` field is the resolved sunrise-day label. The `current` values are calculated at `at`; the `udaya` values are calculated at the selected day's sunrise. The response's `solar_events` identify sunrise, sunset and next sunrise for that day.

The endpoint must not introduce a second response vocabulary or duplicate Panchang calculations. It should resolve the date, then call the same internal application service used by `GET /api/v1/panchang`.

The existing date-explicit endpoint remains available and unchanged. No route should return placeholder, illustrative, or fabricated astronomical values.

## 3. Sunrise-day resolver contract

Proposed pure application-service boundary:

```python
resolve_panchang_day(
    *,
    instant_utc: datetime,
    latitude_deg: float,
    longitude_deg: float,
    timezone_name: str,
    astronomy_provider: AstronomyProvider,
) -> SunriseDayResolution
```

The result should contain:

- `panchang_date`: local Gregorian date on which the selected sunrise occurs;
- `sunrise_utc`: selected day's sunrise;
- `sunset_utc`: selected day's sunset;
- `next_sunrise_utc`: following local date's sunrise;
- `timezone_name`: validated IANA timezone used for the local-date windows.

All event instants are timezone-aware UTC datetimes. The selected day is the half-open interval:

`[sunrise_utc, next_sunrise_utc)`

The resolver must validate the input instant and coordinates before provider calls. Latitude and longitude must be finite (not NaN or positive/negative infinity) and within their inclusive WGS84 ranges. It must convert the instant into the supplied IANA timezone to identify the local civil date, then evaluate the candidate sunrise intervals for the preceding local date and the current local date. Exactly one interval must contain the instant. The label is the local date of that interval's first sunrise, not the civil date of `at`.

This handles the ordinary pre-sunrise case: if `at` is before today's sunrise, the selected interval is the previous local date's sunrise-to-today-sunrise interval. If `at` is at or after today's sunrise, the selected interval is today's interval. Comparisons are performed on UTC instants, not formatted local clock strings.

For each candidate local date, the provider must be queried with timezone-aware local-midnight bounds for that date and the following date, independently constructed using IANA timezone rules. Validate that sunrise and sunset belong to the requested local-date window, that the next sunrise belongs to the following local-date window, and that each event set is chronological (`sunrise < sunset < next_sunrise`). The two candidate intervals must share the same boundary sunrise and must not overlap or leave a gap. The resolver must explicitly test the preceding-date and current-date windows; it must not derive a next local day by adding 24 hours.

The implementation must fail closed if zero or multiple intervals contain the instant, if a required sunrise is unavailable, or if the provider returns invalid chronology. Do not silently fall back to midnight, a fixed offset, a nearby station, or another provider.

## 4. Timestamp and timezone validation

- Accept the RFC 3339 timestamp profile specified in Section 2: full date, `T` separator, full time including seconds, and either `Z` or a numeric `±HH:MM` offset. Reject naive timestamps, missing offsets, invalid offsets, whitespace variants and non-RFC-3339 forms consistently. Fractional seconds may be accepted.
- Validate that the supplied offset matches the IANA timezone's offset at that exact represented instant, not merely at the local civil date.
- Convert to UTC before comparing event instants.
- Use IANA timezone rules for each local midnight; never assume a local day is 24 hours.
- DST transition days can be 23 or 25 hours. The provider must receive timezone-aware local-midnight bounds generated independently for each date.
- For repeated local times during a DST fall-back fold, accept either RFC 3339 offset only when it maps to the supplied IANA timezone's actual offset at that instant. Test both valid fold offsets and reject a mismatched offset.
- Do not infer the timezone from latitude/longitude or the browser.
- Preserve the distinction between the civil date of `at` and the resolved sunrise-day label.

## 5. Solar-event convention gate

The current provider prototype uses a solar-centre altitude threshold of approximately -0.833333 degrees. This is a candidate implementation parameter only, not an approved project convention.

Before production activation, IKS research owners must approve and version the complete sunrise definition, including:

1. apparent/geometric position basis and reference frame;
2. solar limb and refraction treatment;
3. horizon/altitude threshold and observer elevation policy;
4. coordinate datum and any location elevation input;
5. timezone and civil-date boundary policy;
6. polar and high-latitude no-sunrise/no-sunset handling;
7. provider and ephemeris identity, supported date coverage and provenance;
8. acceptable numerical tolerance and independent reference fixtures.

Do not expose the candidate threshold as an approved profile. Do not activate the endpoint until an approved profile binds these choices to a versioned provider configuration.

## 6. Edge cases and expected outcomes

| Case | Required behavior |
|---|---|
| Before local sunrise | Resolve to the previous local date's sunrise interval |
| Exactly at sunrise | Include the instant in the new interval (`[start, end)`) |
| Exactly at next sunrise | Exclude it from the old interval and include it in the next interval |
| After local sunset, before next sunrise | Keep the current sunrise-day label |
| UTC date differs from local date | Use IANA local date for candidate windows |
| DST transition | Use real timezone-aware local midnights; do not add 24 hours |
| No sunrise / polar day or night | Return a typed unavailable result; never guess |
| Missing sunset | Treat the selected solar-event set as unavailable unless an approved policy explicitly says otherwise |
| Provider out of coverage | Return a typed unsupported-range error |
| Provider internal defect | Surface as an internal provider error; do not mislabel it as unsupported coverage |
| Invalid or mismatched timezone offset | Return request validation error |
| Non-finite or out-of-range coordinates | Return request validation error |
| Ambiguous or overlapping candidate intervals | Fail closed and emit diagnostics; do not pick one arbitrarily |

## 7. Error contract

Proposed stable error codes:

- `INVALID_TIMESTAMP`
- `TIMESTAMP_OFFSET_MISMATCH`
- `INVALID_TIME_ZONE`
- `INVALID_COORDINATES`
- `SUNRISE_UNAVAILABLE`
- `ASTRONOMY_DATE_UNSUPPORTED`
- `SUNRISE_INTERVAL_NOT_FOUND`
- `SUNRISE_INTERVAL_AMBIGUOUS`
- `CONVENTION_NOT_APPROVED`
- `UNKNOWN_PROFILE`
- `ASTRONOMY_PROVIDER_ERROR`

HTTP mapping for the new endpoint:

| Condition | HTTP | Error code |
|---|---:|---|
| Invalid timestamp, timezone, or coordinates | 400 | Corresponding `INVALID_*` code |
| Timestamp offset does not match IANA timezone | 400 | `TIMESTAMP_OFFSET_MISMATCH` |
| Unknown `profile_id` | 404 | `UNKNOWN_PROFILE` |
| Known profile exists but is draft, deprecated, or otherwise not approved for use | 409 | `CONVENTION_NOT_APPROVED` |
| No approved profile is available when no profile is specified | 409 | `CONVENTION_NOT_APPROVED` |
| Required solar event unavailable or interval cannot be resolved | 503 | `SUNRISE_UNAVAILABLE` or the relevant `SUNRISE_INTERVAL_*` code |
| Supported ephemeris/date coverage exceeded | 422 | `ASTRONOMY_DATE_UNSUPPORTED` |
| Unexpected provider defect or internal calculation failure | 500 | `ASTRONOMY_PROVIDER_ERROR` |

The final mapping must be fixed in the OpenAPI contract and tests before implementation. Internal provider exceptions must be logged server-side with a correlation identifier; the response must not expose raw traces, internal filesystem paths, kernel locations or unverified provider provenance. Error details may include the requested instant, timezone and a safe diagnostic code.

## 8. Test plan before implementation is accepted

### Resolver unit tests with a controlled provider

- Before sunrise resolves to previous local date.
- At sunrise is included in the new day.
- At next sunrise rolls to the following label.
- After sunset retains the same Panchang date.
- UTC/local date rollover.
- DST 23-hour and 25-hour local-day windows.
- Verify provider calls use the preceding and current local-date windows with independently constructed timezone-aware local-midnight bounds.
- Verify event sets are within their requested local-date windows and satisfy sunrise < sunset < next sunrise.
- Verify adjacent candidate intervals share the same sunrise boundary, with no gap or overlap.
- Invalid coordinates, including NaN and positive/negative infinity, timezone and offset mismatch.
- RFC 3339 parsing: valid UTC `Z`, valid numeric offsets, rejected naive/malformed timestamps, and both valid offsets in a DST fold.
- No sunrise, missing sunset and provider out-of-range.
- Invalid event ordering and zero/multiple matching intervals.
- Provider programming errors remain distinguishable from coverage errors.

### Real-provider integration tests

- Fixed, archived sunrise reference cases at multiple latitudes and seasons.
- At least one DST zone and one date rollover case.
- High-latitude cases around solar-event availability transitions.
- Explicitly record source, coordinates, timezone, elevation assumptions, provider/kernel version, event definition and reference precision.
- Compare the exact approved event definition; do not compare against a source with different refraction or solar-limb assumptions without documenting the difference.

### API tests

- Verify `/current` returns the same response schema as the date-explicit route after successful resolution.
- Verify current and Udaya values use their separate instants.
- Verify finite-coordinate validation, strict timestamp parsing, timezone-offset matching and all documented HTTP/error mappings.
- Verify fail-closed behavior while no profile is approved.
- Verify the existing `GET /api/v1/panchang` behavior and contract remain unchanged.

## 9. Dependency and rollout sequence

The resolver implementation depends on the astronomy-provider interface and provider hardening currently proposed in PR #14 (`feature/astronomy-provider-hardening`). The implementation branch must be based on that provider branch (or its landed commit), not only on the current `feature/backend-panchang-api-v1` base. Keep this documentation proposal independent and design-only; do not merge it merely to obtain the provider dependency.

1. Review this proposal and approve/reject the endpoint shape.
2. Obtain research approval for the sunrise event definition and provider profile; keep the current candidate threshold unapproved until then.
3. Land or otherwise establish the reviewed astronomy-provider foundation from PR #14 before implementing the resolver.
4. Implement the pure resolver and controlled-provider unit tests on a branch based on the provider foundation.
5. Add real-provider sunrise reference tests and provenance checks.
6. Add `GET /api/v1/panchang/current` as an additive route delegating to the shared service.
7. Update OpenAPI documentation and API contract tests.
8. Integrate the frontend against the new route behind the existing fail-closed behavior.
9. Enable successful responses only after the approved convention profile is registered and all acceptance tests pass.

## 10. Explicit non-decisions

This proposal does not approve Lahiri/IAE 1985 or any ayanamsha, does not approve the -0.833333-degree sunrise threshold, does not certify DE440s provenance or accuracy, does not define regional month/festival rules, and does not authorize successful Panchang calculations. The existing v1 endpoint remains fail-closed until the project's research and convention gates are complete.
