# Kalnirnay 2027 printed Panchang — reference extraction plan

## Purpose
Create a traceable, research-only transcription of the 2027 printed Kalnirnay Panchang photographs supplied by the project lead. The data is for comparison and validation of the Panchang engine, not for production display or calculation overrides.

## Source convention
The photographed table header states that the Panchang follows the **North Indian Purnimanta month-reckoning convention**. This is an important source attribute. It must not be conflated with the Marathi regional calendar profile or used as a universal observance convention.

## Extraction workflow
1. Transcribe each monthly table row from the original photograph.
2. Preserve Devanagari names and the printed time string exactly.
3. Record the Gregorian civil date and weekday.
4. Capture Tithi, Nakshatra, Yoga and Karana names and their printed ending times.
5. Keep values such as 25.49 as printed until the source's time notation is independently confirmed; do not silently interpret them as HH:MM.
6. Have a second reviewer compare every row against the photograph.
7. Only after review, add a normalised representation with an explicit conversion rule and tests.
8. Compare the reference with the engine on matching convention and time-basis assumptions; document differences rather than auto-correcting them.

## Important separation
- Astronomical Tithi/Nakshatra/Yoga/Karana transitions are not the same thing as regional festival observance dates.
- A printed North Indian Purnimanta table is not automatically a Maharashtra/Marathi observance source.
- A Tithi end time alone does not determine the observance date. Named observance rules and the relevant sunrise/sunset/moonrise window must be separately sourced and reviewed.
- The photographs are not a verified city-specific sunrise/sunset dataset.

## Current status
The 12 monthly source-photo slots have been indexed in `data/kalnirnay-2027-reference.json`. January 1–9 currently contain a first-pass transcription; all nine rows are explicitly marked as awaiting second-person review. The remaining January rows and all rows for February–December are pending transcription. No row is independently verified. OCR can assist discovery but is not accepted as verified source data. No production code, API response, or live calendar has been changed.

## Acceptance criteria
- All 12 months represented.
- Every row traceable to its source photograph and printed civil date.
- Exact printed strings retained.
- No unresolved OCR ambiguity promoted to verified data.
- Independent second-person review recorded.
- Automated checks cover month/day uniqueness, valid date ranges, time-string preservation and any explicit normalisation.


## Automated structural validation

Run the repository's standard-library validator from the repository root:

```bash
python scripts/validate-kalnirnay-reference.py
```

The validator checks the 12-month structure, ISO dates and month membership, duplicate dates, Marathi weekday/date agreement, required transcription fields, and consistency of the progress counters. It reports the number of rows and independently verified rows.

A passing result is **not** evidence that a row was read correctly from the photograph. Source-photo comparison remains a separate human review step. The validator deliberately does not reinterpret extended-hour strings, calculate Panchang transitions, infer observance dates, or promote a transcription to verified status.
