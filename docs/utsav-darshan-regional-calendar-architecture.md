# Utsav Darshan — Regional Calendar Architecture

## Product behaviour
- Calendar selection defaults to **Auto**.
- Auto uses the selected location's verified state/region to suggest a regional calendar profile.
- Users can switch to Manual and choose a tradition independently of their current city.
- A location must never be treated as proof of a user's personal religious/calendar tradition.
- If a region's verified event dataset is unavailable, show an explicit coverage message. Never fall back to dates from another region.

## Layers
1. Location context: latitude, longitude, IANA timezone, city, state/region, country and provenance/accuracy.
2. Calendar profile resolver: suggested profile, selected profile, selection mode and resolver version.
3. Panchang engine: astronomical instants, local sunrise/sunset and tithi/nakshatra/yoga/karana boundaries.
4. Regional convention engine: amanta/purnimanta month naming, regional new-year rules, sunrise/ksaya-vriddhi tithi handling and tradition-specific observance rules.
5. Festival/observance catalog: dated occurrence plus recurrence rule, category, localized names, significance, region/tradition applicability and evidence.
6. UI: calendar markers, upcoming list, category filters, details and visible coverage/source notes.

## Initial regional profiles
Hindi Panchang, Marathi Panchang, Kannada Panchang, Gujarati calendar, Tamil calendar, Telugu Panchangam, Malayalam calendar, Bengali Panjika, Odia Panji, Assamese Panjika, Punjabi calendar and Kashmiri calendar.

The current webpage prototype implements the Auto/Manual selector and state-to-profile suggestions. Only the Maharashtra/Marathi 2027 Pune-reference event dataset is connected. Other profiles are explicitly marked as awaiting validated event data; no dates are fabricated or borrowed across regions.

## Suggested event record
- id
- canonical_event_id (for cross-region equivalents)
- region_id and calendar_profile_id
- names: English, native script, optional transliterations
- category: festival, purnima, amavasya, jayanti, vrat, observance
- occurrence_date_local and timezone
- tithi, paksha, masa and observance window (where applicable)
- rule_id / recurrence_rule and applicable sampradaya
- location scope and regional variants
- significance/description
- source references, license/attribution, reviewed_by, review_status and confidence

## Critical date rules
- Store astronomical event instants in UTC; derive local observance dates using the selected location's timezone and the chosen calendar's sunrise convention.
- Do not hardcode recurring lunar festivals to a fixed Gregorian date.
- Model tithi spans and sunrise intersections, including cases where tithi is क्षय (omitted at sunrise) or वृद्धि (present at two sunrises).
- A festival occurrence may have a separate ritual/muhurta window from its civil display date.
- Clearly disclose when a date is a curated reference rather than a live calculation.

## Delivery phases
1. **Web preview foundation:** Auto/Manual selector, regional profiles, state-based suggestions, explicit coverage states; preserve existing location controls.
2. **Validated calendar engine:** choose and validate a Panchang/ephemeris source, timezone/sunrise engine and regional convention rules.
3. **Regional data packs:** source and review each region's festival catalog; document licensing and attribution before importing data.
4. **QA:** compare sample dates against at least two trusted regional Panchang references for representative cities and years; test timezone boundaries, DST, tithi edge cases and manual overrides.
5. **Release:** only mark a profile as supported when its dataset and date rules pass review.

## Current preview limitations
- Year-specific Maharashtra sample uses Pune as its reference.
- State-to-profile mapping is a suggestion, not a claim that every person in that state follows one tradition.
- Non-Maharashtra profiles currently show a not-yet-connected state; their dates are not populated.
- The current base Panchang formulas are prototype-level and must not be treated as a validated production ephemeris.
