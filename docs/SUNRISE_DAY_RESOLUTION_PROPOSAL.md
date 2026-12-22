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
| `latitude` | number | WGS84 geodetic latitude in decimal degrees, -90 to 90 |
| `longitude` | number | WGS84 geodetic longitude in decimal degrees, -180 to 180 |
| `timezone` | string | IANA timezone identifier |
| `at` | string | ISO-8601 instant with explicit numeric UTC offset |

Optional:

| Parameter | Type | Meaning |
|---|---|---|
| `profile_id` | string | Explicit approved convention profile; no implicit default until one is approved |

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

The resolver must validate the input instant and coordinates before provider calls. It must convert the instant into the supplied IANA timezone to identify the local civil date, then evaluate the candidate sunrise intervals for the preceding local date and the current local date. Exactly one interval must contain the instant. The label is the local date of that interval's first sunrise, not the civil date of `at`.

This handles the ordinary pre-sunrise case: if `at` is before today's sunrise, the selected interval is the previous local date's sunrise-to-today-sunrise interval. If `at` is at or after today's sunrise, the selected interval is today's interval. Comparisons are performed on UTC instants, not formatted local clock strings.

The implementation must fail closed if zero or multiple intervals contain the instant, if a required sunrise is unavailable, or if the provider returns invalid chronology. Do not silently fall back to midnight, a fixed offset, a nearby station, or another provider.

## 4. Timestamp and timezone validation

- Require an ISO-8601 timestamp with an explicit UTC offset.
- Validate that the supplied offset matches the IANA timezone's offset at that exact instant.
- Convert to UTC before comparing event instants.
- Use IANA timezone rules for each local midnight; never assume a local day is 24 hours.
- DST transition days can be 23 or 25 hours. The provider must receive timezone-aware local-midnight bounds generated independently for each date.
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
| Ambiguous or overlapping candidate intervals | Fail closed and emit diagnostics; do not pick one arbitrarily |

## 7. Error contract

Proposed stable error codes for the new endpoint:

- `INVALID_TIMESTAMP`
- `TIMESTAMP_OFFSET_MISMATCH`
- `INVALID_TIME_ZONE`
- `INVALID_COORDINATES`
- `SUNRISE_UNAVAILABLE`
- `ASTRONOMY_DATE_UNSUPPORTED`
- `SUNRISE_INTERVAL_NOT_FOUND`
- `SUNRISE_INTERVAL_AMBIGUOUS`
- `CONVENTION_NOT_APPROVED`

HTTP mapping should follow the existing API error conventions. Request errors are 400; unknown explicit profiles are 404; missing approval or unavailable solar events are 409 or 503 according to whether the condition is a project gate or temporary provider availability; supported-range failures are 422. The final mapping must be fixed in the OpenAPI contract and tests before implementation.

Error details may include the requested instant, timezone, and provider diagnostic code. Do not return internal filesystem paths, raw exception traces, or unverified provider provenance.

## 8. Test plan before implementation is accepted

### Resolver unit tests with a controlled provider

- Before sunrise resolves to previous local date.
- At sunrise is included in the new day.
- At next sunrise rolls to the following label.
- After sunset retains the same Panchang date.
- UTC/local date rollover.
- DST 23-hour and 25-hour local-day windows.
- Invalid coordinates, timezone and offset mismatch.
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
- Verify the frontend can omit `date` only on the new route.
- Verify fail-closed behavior while no profile is approved.
- Verify the existing `GET /api/v1/panchang` behavior and contract remain unchanged.

## 9. Rollout sequence

1. Review this proposal and approve/reject the endpoint shape.
2. Obtain research approval for the sunrise event definition and provider profile; keep the current candidate threshold unapproved until then.
3. Implement the pure resolver and controlled-provider unit tests.
4. Add real-provider sunrise reference tests and provenance checks.
5. Add `GET /api/v1/panchang/current` as an additive route delegating to the shared service.
6. Update OpenAPI documentation and API contract tests.
7. Integrate the frontend against the new route behind the existing fail-closed behavior.
8. Enable successful responses only after the approved convention profile is registered and all acceptance tests pass.

## 10. Explicit non-decisions

This proposal does not approve Lahiri/IAE 1985 or any ayanamsha, does not approve the -0.833333-degree sunrise threshold, does not certify DE440s provenance or accuracy, does not define regional month/festival rules, and does not authorize successful Panchang calculations. The existing v1 endpoint remains fail-closed until the project's research and convention gates are complete.
