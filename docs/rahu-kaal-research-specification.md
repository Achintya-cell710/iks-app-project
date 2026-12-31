# Rahu Kaal — Research and Calculation Specification

**Status:** Research candidate; not approved for production  
**Version:** 0.1  
**Scope:** Daytime Rahu Kaal (Rahu Kalam / Rahu Kala) for KalaDrishti  
**Audience:** IKS research reviewers, Panchang/backend engineering, frontend

## 1. Purpose

Define a transparent, reproducible, locally calculated daytime Rahu Kaal feature. The objective is to implement the calculation in KalaDrishti rather than call a third-party timing API at runtime.

Separate three decisions:
1. **Traditional convention:** what period is called Rahu Kaal and which weekday selects which part.
2. **Astronomical inputs:** how local sunrise and sunset are calculated.
3. **Software behaviour:** timezone handling, interval arithmetic, rounding, validation and failure modes.

A deterministic implementation is not automatically a traditionally approved implementation. The convention and solar-event model must be reviewed before timings are presented as authoritative.

## 2. Definition and interpretive boundary

Rahu Kaal is a period in Hindu calendrical and muhurta practice traditionally treated as unfavourable for initiating certain auspicious activities. It is a calendrical/muhurta convention, not an observed astronomical event caused by the physical planet Rahu.

Describe the practice neutrally and respectfully. Do not claim that an activity will certainly fail, that harm is scientifically established, or that users must stop activities already underway.

Initial product scope: **daytime Rahu Kaal only**. Nighttime variants and other related periods require separate research and approval.

## 3. Candidate traditional method

The leading candidate is the widely used daytime method that divides the interval from local sunrise to local sunset into eight equal parts. One part is assigned to each weekday.

| Local weekday | Selected segment (1-based) |
|---|---:|
| Sunday (Ravivara) | 8 |
| Monday (Somavara) | 2 |
| Tuesday (Mangalavara) | 7 |
| Wednesday (Budhavara) | 5 |
| Thursday (Guruvara) | 6 |
| Friday (Shukravara) | 4 |
| Saturday (Shanivara) | 3 |

This is a **candidate convention**, not yet an IKS-approved universal rule. Research references describe other named approaches and regional/textual differences. The reviewer must confirm whether KalaDrishti should adopt this daytime Yamardha/eighth-part method and document the scope.

### 3.1 Weekday assignment

Candidate rule: use the weekday of the requested local Gregorian date in the selected IANA timezone. The calculation is tied to that local date's sunrise and sunset.

Reviewer decision required: confirm that this weekday assignment is the intended Panchang convention, especially for unusual civil-time/date-boundary cases. Do not silently use the UTC weekday.

## 4. Mathematical definition

Inputs:
- d: requested local Gregorian date.
- z: IANA timezone for the selected location.
- S: instant of local sunrise on date d, represented internally as timezone-aware UTC.
- E: instant of local sunset on date d, represented internally as timezone-aware UTC.
- n(d): weekday segment number from the table above.

Daylight duration: D = E - S  
One segment duration: L = D / 8

Rahu Kaal interval:
- R_start = S + (n(d) - 1) × L
- R_end = S + n(d) × L

The interval is half-open: [R_start, R_end). The start is included; the end is excluded for programmatic interval checks.

### 4.1 Arithmetic requirements

- Calculate using full-precision instants/durations, not rounded display strings.
- Do not assume sunrise is 06:00, sunset is 18:00, or that each segment is 90 minutes.
- Do not use a fixed weekday clock-time lookup table.
- Keep solar instants timezone-aware and normalized to UTC at the calculation boundary.
- Convert final start/end instants to the requested IANA timezone only for display/serialization.
- Round only at presentation. The display rounding policy must be approved and consistent (candidate: nearest minute, with a documented tie rule).
- The end of segment 8 must equal the supplied sunset instant before display rounding.

## 5. Astronomical input requirements

Rahu Kaal arithmetic itself requires only sunrise and sunset. Accuracy therefore depends directly on the solar-event calculation.

Choose and document one solar-event convention before production activation, including:
- solar centre/upper-limb definition;
- atmospheric refraction and horizon correction;
- observer elevation treatment, if any;
- geodetic coordinate model;
- calculation engine and ephemeris identity/version;
- time scale and UTC conversion;
- treatment of dates/locations where sunrise or sunset cannot be determined.

The currently explored Skyfield/DE440s implementation and its -0.8333333333° horizon setting are engineering candidates only. They are not automatically equivalent to every Indian almanac's convention and must not be described as approved without comparison and reviewer sign-off.

### 5.1 Required input validation

Reject or return an explicit unavailable state when:
- latitude is outside [-90, 90] degrees;
- longitude is outside [-180, 180] degrees;
- timezone is not a valid IANA identifier;
- sunrise/sunset are naive datetimes or are not normalized to UTC at the calculation boundary;
- sunrise is not strictly earlier than sunset;
- solar events do not belong to the requested local date under the selected timezone;
- the solar provider cannot determine an event (e.g. polar day/night or unsupported coverage);
- the provider/kernel is missing, unverified or outside its supported date range.

Never fill missing solar events with a fixed time, nearby city's values, or an unlabelled approximation.

## 6. Regional and textual research questions

The IKS reviewer should record decisions on:
1. Is the eight-part daytime method the appropriate KalaDrishti baseline?
2. Which primary Sanskrit/vernacular textual source and edition support the weekday allocation? Record exact verse/page/edition where possible.
3. Are there Maharashtra-specific or other regional practices that should be documented?
4. Is the weekday selected by local civil date or by another sunrise-based Panchang-day rule?
5. Is daytime-only scope appropriate for the first release?
6. Are accepted alternative methods (e.g. named month/weekday/half-day variants) relevant context?
7. How should Rahu Kaal be explained when it overlaps another traditionally favourable period?
8. What wording explains customary avoidance of starting selected activities without making deterministic claims?

Do not present translator commentary as an original Sanskrit verse. Distinguish primary text, commentary, modern Panchang practice and software-provider documentation.

## 7. Product requirements

For the first approved release, display:
- label: Rahu Kaal / राहु काल (subject to language review);
- start and end in the selected location's local time;
- local date and location;
- timezone identifier or a clear location/timezone label;
- calculation/convention status and a concise explanation;
- unavailable state when solar inputs are unavailable.

Optional later enhancements (not part of initial acceptance): countdown, notifications, weekly view, Yamagandam and Gulika Kalam.

Do not display an illustrative time as a real daily result. Do not display an unapproved preview as authoritative. The current production Panchang endpoint must remain fail-closed until the convention and solar inputs are approved.

## 8. Edge cases and expected behaviour

| Case | Expected behaviour |
|---|---|
| Daylight duration not positive | Reject solar input; no result |
| Sunrise/sunset missing | Return unavailable with reason; no fallback time |
| Invalid timezone | Reject request |
| Timezone offset/DST change | Use IANA timezone rules; calculate from UTC instants |
| Different sunrise/sunset by season | Recompute all eight segments from that day's actual duration |
| Very short/long daylight | Apply formula only if provider supports location/date and reviewer approves scope |
| Display rounding makes adjacent boundaries appear equal | Keep precise internal instants; apply one documented display policy |
| Date/location changes | Recompute; never reuse a fixed clock-time table |
| Solar convention not approved | Keep result preview-only or unavailable; do not call it authoritative |

## 9. Verification and test plan

### 9.1 Unit tests

- Assert weekday-to-segment mapping for all seven weekdays.
- Assert segment 1 begins at sunrise and segment 8 ends at sunset.
- Assert each segment is exactly one eighth of daylight duration (within floating-point tolerance).
- Assert selected interval matches weekday mapping.
- Assert local serialization uses the requested IANA timezone and correct offset.
- Assert invalid timezone, naive timestamps, non-UTC inputs, invalid event order and date mismatch are rejected.
- Assert DST offset changes are handled through timezone conversion rather than manual offset arithmetic.
- Assert missing/unsupported solar events produce an unavailable response.

### 9.2 Independent reference comparison

Third-party Panchang/almanac sources may be used as **validation references**, not runtime dependencies.

Build a version-controlled reference dataset containing:
- date;
- city and coordinates;
- IANA timezone;
- source name, edition/page or URL and retrieval date;
- published sunrise and sunset;
- published Rahu Kaal start/end;
- our independently calculated sunrise/sunset and Rahu Kaal;
- difference in seconds/minutes;
- rounding convention;
- reviewer notes and disposition.

Minimum sample coverage:
- all seven weekdays;
- multiple months/seasons;
- at least 30 dates for Pune/Maharashtra;
- at least one additional Indian region/city;
- leap-year/date-boundary and timezone regression cases where applicable.

Investigate every discrepancy. Do not tune the engine merely to imitate one provider's rounded output. Explain differences caused by solar definitions, coordinates, elevation, rounding or traditional method.

### 9.3 Acceptance thresholds

The IKS reviewer and engineering owner must set explicit tolerances after the reference convention is fixed. Until then, do not invent a pass threshold. Report raw differences and reasons for known discrepancies.

## 10. Implementation contract

The calculation module should be pure and deterministic. Proposed interface:

    calculate_rahu_kaal(local_date, sunrise_utc, sunset_utc, timezone_name)

It should return structured data containing local date, timezone, selected segment number, sunrise and sunset instants, exact start and end instants, exact duration and calculation/convention status.

The module must not fetch a third-party API, infer a location, choose an ayanamsha, or silently select a solar convention. Solar-event calculation belongs behind the project's astronomy-provider boundary.

Production API integration must only expose a result after an approved convention profile and verified solar provider are configured. Preview data must be visibly marked non-production.

## 11. Research references and their role

These are research leads and comparison references, not authorities that the application should call at runtime:

1. **Drik Panchang — Rahu Kalam explanation:** practical description of the daytime eighth-part method, weekday mapping and discussion of alternative methods. Verify exact page/version and archive reviewed content in the project research record.
2. **Rashtriya Panchang / Positional Astronomy Centre, India Meteorological Department:** reference for published Indian calendrical and solar data. Use the relevant year/edition and city data; document solar convention and rounding rather than assuming it matches our engine.
3. **Uttara Kalamrita:** investigate the relevant edition and distinguish original text from translator/editor notes. Do not cite commentary as an original verse.
4. **Kalaprakasika:** obtain a traceable edition and verify exact passage/page before treating it as textual evidence.
5. **Regional Panchang publications:** compare Maharashtra practice and other regional methods; record publisher, edition, location and calculation notes.

Replace general references with exact bibliographic details, page/verse references and archived source evidence before final sign-off. A web article alone is not sufficient to settle a classical-text claim.

## 12. Approval record

| Gate | Owner | Status |
|---|---|---|
| Traditional daytime method and weekday mapping | IKS reviewer / Acharya | Pending |
| Textual and regional interpretation | IKS research | Pending |
| Solar-event convention | Astronomy/backend + IKS reviewer | Pending |
| Independent reference dataset | Research + backend | Pending |
| Rounding and timezone policy | Backend | Pending |
| User-facing wording | IKS research + product | Pending |
| Production activation | Project owner after all gates | Blocked |

## 13. Current project decision

- The weekday/eighth-part implementation in PR #129 is an engineering draft of the candidate method.
- It is not a signed-off traditional convention.
- It is not a validated solar-event implementation for production.
- The production Panchang endpoint must remain fail-closed.
- No live UI should show a guessed or preview-only Rahu Kaal time as authoritative.
- Once research gates are approved, KalaDrishti will calculate timings locally using its own verified astronomy provider and this deterministic formula; third-party sources remain optional validation references, not runtime dependencies.
