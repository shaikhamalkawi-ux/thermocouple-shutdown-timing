# DGIG Explorer V2 — interactive certificate demonstration

[Launch the public HTML app](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/). The [versioned standalone HTML](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/blob/507a8c0950dc8a6bf3701737025e90bd88491b2c/docs/index.html) is also available. Use it without Python, a server, or an account.

## Quick example

1. Keep the default threshold 80 °C and both error radii 0.35 K.
2. Base observations give a strict fixed-pair conflict. Selecting the latest extra reading does not separate it.
3. Choose **Try full extra history**. In the first synthetic scenario, the critical input radius is 0.500 K, so the pair separates at 0.35 K. At 0.50 K it overlaps at equality.
4. Select **Full history remains ambiguous** to see a persistent conflict. Change the decision sample or the reference uncertainty to inspect the reference-label gate.

The advanced editor accepts 2–100 aligned samples in a numeric CSV with up to two decimal places. It supports custom input, complete native-time event sets, all three nested menu comparisons, exact overlap limits, a common observation witness where it exists, coordinate-level diagnostics, and JSON/CSV export. No user data are uploaded. The supplied examples are synthetic, and a separated pair is not a general identification or plant-safety guarantee.

## Verification

The app remains standalone HTML/JavaScript. Python is only used for scientific and development verification. The optional browser check uses Playwright:
```bash
python -m pip install playwright
python -m playwright install chromium
python reproducibility/2026-12-dgig-explorer-v2/verify_explorer_v2.py
```
Alternatively set CHROMIUM_EXECUTABLE_PATH to an installed Chromium executable. The verifier accepts an explicit HTML path as its first argument and writes screenshots and QA in a temporary directory.

[QA record](QA.json): 3,100 independently enumerated first-event-set cases, 55,566 nested-menu configurations, UI, exports, invalid/custom inputs and mobile layout passed in local Chromium; zero JavaScript errors and external requests. The exact tested HTML Git blob is c08dd62345539d53da61f486b00382863f0f33ed. [GitHub Pages deployment](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/actions/runs/47650319259) completed successfully. Direct remote browser access was unavailable in the research workspace; the local test used identical HTML.

This tool specializes a finite-record interval-box certificate; it neither executes the full industrial replay nor estimates physical dynamics, calibrated uncertainty or operational safety. Original data and restricted archives remain separate. No new license or DOI is assigned.
