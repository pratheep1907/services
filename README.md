# Task 01: Build responsive pages (practice project, synthetic data)

## Run
Open `site/index.html`. To rebuild (Python 3, no packages needed): `python build.py`

## Workflow
`input/practice-data.csv` (unchanged original) -> `build.py` (validates rows) -> `site/` (HTML and CSS)

## Tools
Python, HTML, CSS. Layout check: Playwright with headless Chromium. Built with AI assistance (Claude).

## Rules and assumptions
- service_id: `SERVICE-` plus 4 digits, unique. A row without it is rejected.
- duration_min: positive whole number (minutes). price: zero or more, up to 2 decimals; currency not given.
- available_slot: 24-hour HH:MM; date and time zone not given.
- Other missing values show as "Not provided"; nothing is filled in. Invalid rows are rejected and logged.
- Names repeat, so links include the ID.
- `input/mock-input.json` matches the CSV and is not used by the build.

## Accessibility features
Language set, skip link, headings, labelled values, visible focus, light and dark colours, single column on small screens.

## Tests
See `validation.csv`. Test inputs, logs and outputs are in `tests/`. To repeat one: `python build.py tests/invalid.csv tests/out-invalid`

## Changes from the input
No values changed. "minutes" is added after durations.

## Limitations
Static pages with no booking, search or filtering. No screen reader or formal WCAG audit was done. Not tested on a physical device.
