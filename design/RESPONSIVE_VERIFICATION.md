# Responsive verification evidence — KalaDrishti UI/UX

**Status:** Not yet verified — evidence capture is a release blocker for PR #3.  
**Branch:** `feature/uiux-regional-dates-nakshatra`  
**Required viewports:** phone (390 × 844), tablet (768 × 1024), desktop (1440 × 900).

## Required evidence

| Target | Viewport | Required checks | Result |
|---|---:|---|---|
| Phone | 390 × 844 | No horizontal page overflow; six navigation destinations remain usable; cards stack; location sheet and Hora list fit the viewport; touch targets remain usable. | Not run |
| Tablet | 768 × 1024 | Navigation and content adapt without stretching the phone shell; card grids and Nakshatra detail remain readable; no clipped controls. | Not run |
| Desktop | 1440 × 900 | Bounded content width; navigation remains usable; two-column layouts do not create excessive line length; calendar/Hora content remains readable. | Not run |

## Evidence capture protocol

1. Serve the exact PR branch build in a browser.
2. Set each viewport above and capture a screenshot of the Today screen and at least one dense screen (Calendar or Grahas).
3. Record browser/version, viewport, screenshot filenames, horizontal-overflow measurement, and any issues found.
4. Repeat after fixes. Do not mark a viewport passed without the screenshot and measured result.

**Important:** this file is a test plan, not proof of successful responsive verification. No phone, tablet or desktop pass is claimed until the page has been run and the evidence is attached.
