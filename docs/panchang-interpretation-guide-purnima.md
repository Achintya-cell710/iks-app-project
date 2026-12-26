# Panchang Interpretation Guide — Purnima

Status: research/design specification; not a ritual ruling or production-ready observance algorithm.
Scope: explain how to read Purnima information already supplied by a Panchang. This document does not change any astronomical calculations or festival dates.

## Core principle

A Panchang may correctly publish the Purnima Tithi and its timings, while a reader may misunderstand what those timings mean. KalaDrishti should teach users to interpret the entry rather than imply that the Panchang itself is incorrect.

**Do not choose an observance date merely by looking at the civil date on which Purnima Tithi ends.** Equally, do not apply a blanket rule that every Purnima observance must fall on the date on which the Tithi begins. The applicable rule depends on the specific observance and its prescribed time-window (for example, sunrise, evening, moonrise, or another specified period), as well as the relevant regional/traditional convention.

## Keep these concepts separate

1. **Tithi interval (astronomical data):** exact local start and end instants of Purnima Tithi, calculated for the selected location and time zone.
2. **Civil-date coverage:** which local calendar dates contain any part of that interval, and whether Purnima is present at relevant reference times.
3. **Observance rule:** the rule used for a named practice (for example, a Purnima vrata, Snana-Dana, or Satyanarayana Puja). Do not assume these practices necessarily share one rule.
4. **Recommended observance date:** the result of applying a verified rule to the interval and location.
5. **Tradition/source context:** regional calendar convention, lineage or authority, and the source/version that supports the rule.

## User-facing explanation

When a user opens a Purnima entry, show:

- Purnima Tithi begins: local date and time.
- Purnima Tithi ends: local date and time.
- Tithi at sunrise: present / absent, with the local sunrise time.
- Tithi at any other relevant reference time: present / absent, explicitly naming that reference time (such as moonrise or evening).
- Observance selected: name the particular observance; do not show one generic “Purnima date” as if it applies to every practice.
- Recommended date: only when the corresponding observance rule has been verified for the selected tradition and location.
- Why this date: a short, plain-language explanation of the rule and the Tithi overlap that triggered it.
- Source and confidence: named source, regional scope, review status, and last verification date.

Suggested educational copy:

“Purnima is a Tithi, not a fixed midnight-to-midnight day. Its start and end times can span two civil dates. The date printed beside a calendar entry is interpreted using the rule for the particular observance. Check the Tithi timings and the relevant observance period; do not automatically select the date on which the Tithi ends.”

## Worked case: Pune, Margashirsha Purnima, December 2026

This is a useful boundary example for the UI because the Tithi, observance listing, and astronomical full-phase moment fall across two civil dates.

- Pune Purnima Tithi: 23 Dec 2026, 10:47 AM to 24 Dec 2026, 6:57 AM IST (Drik Panchang's Pune Purnima listing; its day-panchang page independently shows the same interval).
- Drik Panchang lists Margashirsha Purnima Vrat on 23 Dec 2026 for Pune.
- The astronomical Full Moon peak is 24 Dec 2026 at 6:58 AM IST; it is also described as a Supermoon.
- The KalaDrishti Calendar screenshot supplied for review currently marks 24 Dec as “Pur” / “Shukla Purnima”. This risks making users infer that the astronomical full-phase date is automatically the observance date.

References:
- Drik Panchang, Pune 2026 Purnima dates: https://www.drikpanchang.com/vrats/purnimasidates.html?geoname-id=1259229&year=2026
- Drik Panchang, Pune day Panchang for 23 Dec 2026: https://www.drikpanchang.com/panchang/day-panchang.html?date=23%2F12%2F2026&geoname-id=1259229
- timeanddate, December 2026 Moon phases: https://www.timeanddate.com/news/astronomy/moon-december-2026

Interpretation for product design: show **Purnima observance (23 Dec)** separately from **astronomical Full Moon peak / Supermoon (24 Dec)**. Do not infer that every Purnima-related practice must be observed on 23 Dec from this one example; the cited Vrat date is specific to the listed observance and Pune. The screenshot's calendar marker should be reviewed against the intended meaning of the marker before changing code.

## Decision-engine requirements

- Keep astronomical Tithi calculation independent from observance selection.
- Require an explicit observance type before selecting a ritual date.
- Store the rule as structured, reviewable data: rule name, relevant reference period, inclusion/overlap conditions, regional scope, source citation, reviewer, and version.
- Handle boundary cases where Tithi changes close to sunrise, sunset, moonrise, or another prescribed period. Use exact instants and the selected location's time zone.
- Distinguish a Tithi's civil-date span from the date recommended for a particular observance.
- If no verified rule exists for the selected tradition/observance, display the Tithi timings and say “observance rule not yet verified”; do not guess or silently fall back to another region's rule.
- Preserve the user's selected calendar tradition. Location may supply sunrise and local-time context, but must not silently replace the selected tradition.
- Explain when two traditions or observance types legitimately produce different dates; do not label one universally wrong without evidence.

## Validation required before implementation

1. Ask a qualified Acharya/Panchang expert for at least two concrete Purnima examples: one where Tithi spans two civil dates and one boundary/exception case.
2. For each example, record the location, Tithi start/end, sunrise and any other relevant reference time, named observance, recommended date, and the expert's reasoning.
3. Ask whether the rule applies to Purnima generally or only to a named practice (such as vrata, Snana-Dana, or Satyanarayana Puja).
4. Cross-check the explanation against a recognised regional Panchang or authoritative traditional source for the same location and tradition.
5. Have a regional reviewer approve the wording and rule before enabling automated recommendations.

## Out of scope

- This guide does not assert one universal Purnima observance rule.
- It does not prescribe religious practice or guarantee spiritual results.
- It does not alter the current Maharashtra 2027 festival dataset.
- It does not infer rules for Amavasya or other Tithis from Purnima.
- It does not replace advice from a user's chosen Acharya or tradition.

## Acceptance criteria

- A user can distinguish the Purnima Tithi interval from an observance date.
- The app never selects the day after Tithi-end simply because it is the next civil date.
- Every recommended observance date names its observance type, rule, location/tradition scope, and source.
- Unsupported or unreviewed cases are clearly marked rather than guessed.
- The existing Panchang dates and calculation engine remain unchanged until the rules are independently validated.
