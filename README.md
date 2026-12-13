# DGIG | Thermocouple first-crossing and shutdown-event timing

**Public repository for research code, derived result ledgers, and reproducibility documentation only.** The working manuscript, its PDF supplement, and journal-preparation source files are **not hosted in the current public branch**. The research has not been accepted or submitted to a journal, and no journal/software DOI or general code-reuse license has been assigned.

## Scientific question and bounded evidence

The study asks whether improving temperature reconstruction or moving a thermocouple preserves the first time a threshold-defined heating-termination criterion is satisfied. The question concerns **recorded-trace event timing**, not controller installation or proven safe sensor replacement.

- Original measurements: Weber et al., [Mendeley Data Version 2](https://doi.org/10.17632/3pp86gdvh4.2), Tests 4–9 for the six source-controlled heating runs; original source CSV bytes are not mirrored here.
- Original reported rule: trailing 15-minute temperature-gradient criterion below 1 K/min, applied to source sensor TR404-108e.
- Candidate comparison: the nearest alternative, TR404-085d at 80 mm radial position, first satisfies the reconstructed criterion 23.59–31.12 min before the **logged command** in the six recorded heating runs.
- Internal D50 stress check: a seven-knot temperature-fitted map decreases temperature RMSE by 94.96% and 96.03% in Tests 5 and 9, respectively, but neither mapped first crossing is observed by the chosen **reconstructed source-event deadline** within the short available horizons. Event times thereafter are unknown.
- None of these outcomes records an actual alternative-sensor-controlled heater shutdown. Six runs on one apparatus—not 24 independent experimental units—underlie the physical comparison.

The historical supervisory derivative routine was not recovered; the publicly inspectable finite-interval event rule is *source-compatible*, **not byte-identical PLC code**. Independent ice-storage/PCM-TES logs support only diagnostic distinctions among temperatures, threshold predicates, process flags and actuator states, not transferable replacement-controller validation.

## Event-lead certificate source-only release (November 2026)

The [joint threshold and raw-error early-event certificate](reproducibility/2026-11-event-lead/README.md) includes two full source-data replay programs, 24 dependent-case result summaries and 1,200-case numerical verification fingerprints. Its lead bounds are conditional on a hypothetical raw-sample error box, a retrospectively varied threshold, and an unchanged logged command and source-compatible 15-minute rule—not demonstrated sensor tolerances or actual replacement-controlled shutdowns. No working manuscript PDF or original Weber data is redistributed.

## Public files

| Path | Contents and role |
| --- | --- |
| [`reproducibility/2026-11/`](reproducibility/2026-11/README.md) | Source-only Weber first-crossing and D50 archives, supporting mathematical modules, instructions and explicit replay limitations |
| [`reproducibility/2026-11/scripts/`](reproducibility/2026-11/scripts/) | Readable key Python scripts |
| [`src/`](src/) and [`tests/`](tests/) | Standalone event helper and 12 synthetic tests, **not** the historical PLC program |
| [`results/`](results/) | 24 primary and 2 D50 manuscript-transcribed rounded result rows; not raw measurements |
| [`scripts/check_result_ledger.py`](scripts/check_result_ledger.py) | Rounded-ledger arithmetic/format consistency tests, not raw-data replication |
| [`docs/`](docs/) | Provenance, inference boundaries and precise reproducibility scope |

To reconstruct the primary analysis, obtain the **unmodified nine** `MeasurementData.CSV` inputs from [Weber V2](https://doi.org/10.17632/3pp86gdvh4.2), then follow the instructions and hash admission checks in [the source-only archive README](reproducibility/2026-11/README.md).

To run the basic standard-library tests (Python 3.11+):

```bash
python -m unittest discover -s tests -v
python scripts/check_result_ledger.py
```

These tests check definitions and transcribed ledger arithmetic. A **separate** private fresh-source audit previously reported 24/24 primary comparisons and 466/466 D50 numerical checks. Neither count should be presented as a fresh clone/run of this public repository alone. The historical R13-dependent sensitivity module is not yet independently replayable.

## Provenance, use and citation

The research-code snapshot is pinned at [commit `4b16d30aabe5c549cc27073ad8c7102d94d70ecf`](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/tree/4b16d30aabe5c549cc27073ad8c7102d94d70ecf/reproducibility/2026-11); for current documentation use the latest branch commit SHA. Cite the original [Weber data DOI](https://doi.org/10.17632/3pp86gdvh4.2) and [Weber data article](https://doi.org/10.1016/j.dib.2025.111743) when using their measurements. The [2026 corrigendum](https://doi.org/10.1016/j.dib.2026.113089) adds a contributor acknowledgement; it does not supply a new controller algorithm or altered measurements.

**No license is granted by visibility alone.** Authorship, contributor permissions, and software redistribution rights remain to be resolved. Original Weber/VESPA raw measurements, restricted NIST/PCM source materials, private correspondence and article-preparation drafts are excluded. Do not infer population-level validity, safety, physical energy savings, or prospective controller equivalence from the public calculations.

See [reproducibility scope](docs/REPRODUCIBILITY_SCOPE.md), [data sources](docs/DATA_SOURCES.md), [license status](reproducibility/2026-11/LICENSE_STATUS.md) and [citation/version](reproducibility/2026-11/CITATION_AND_VERSION.md).

## Public manuscript-summary synchronization (22 November 2026)

A [25-row, manuscript-facing derived-result summary](results/dgig_recorded_trace_summary_2026-11.csv) and a [stdlib consistency checker](scripts/check_manuscript_sync.py) now accompany the previously published 24 Weber and two D50 rounded-result rows. [Source and release boundaries](docs/DGIG_PUBLIC_DATA_SYNC_2026-11-22.md) identify the official Weber, Chile, NIST, PCM-TES and VESPA sources and explain which original bytes and unreleased code are **not** hosted here. Run `python scripts/check_manuscript_sync.py` to check presentation consistency; this is **not** an independent full raw-data replay, Chile-controller validation, or physical sensor-substitution experiment. The earlier source-only snapshots remain pinned and unchanged.

## Interactive DGIG certificate explorer (December 2026)

- **HTML application (public, no Python required):** [open the application file](docs/index.html) and use GitHub's Download raw file control, then open `index.html` in a browser. [Direct raw HTML](https://raw.githubusercontent.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/main/docs/index.html) is also publicly accessible as a file.
- Python is reserved for scientific verification and replay, not for the browser interface.
- [Worked synthetic examples and exact-rational verifier](reproducibility/2026-12-dgig-demo/README.md).
- [Original data access register](reproducibility/2026-12-dgig-demo/SOURCE_ACCESS.md).
- **[Launch the interactive HTML application](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/).** GitHub Pages was enabled and its [build and deployment](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/actions/runs/47639505166) completed successfully on 6 December 2026. The deployment record confirms publication; direct browser-access verification was unavailable in the research workspace. The downloadable standalone HTML above remains an alternative.

At the default threshold of 80 °C and two hypothetical error radii of 0.35 K, the first example exhibits a conflicting pair with base observations and with the latest additional reading, but full additional history separates that pair. The second example remains ambiguous with full history. These are synthetic pedagogical examples, not industrial validation or a safety certificate. Existing public research code and source access restrictions are unchanged.

### Fixed-panel scientific verifier (December 2026)

See the [exact-rational S41 companion](reproducibility/2026-12-fixed-panel/README.md) for standalone Python verification, the aggregate fixed-panel result table and the precise scope of the private ledger check. The interactive HTML remains the main public interface. No private witness ledger or raw industrial measurement is redistributed.

### Synthetic spatial-value example

The [S16 educational companion](reproducibility/2026-12-spatial-value/README.md) supplies an exact-rational verification program and a [101-row exact output table](reproducibility/2026-12-spatial-value/spatial_value_exact.csv). No measurements are used. This demonstrates a mathematical counterexample, not physical sensor performance.

### Explorer V2 (6 December 2026)

[Open the upgraded HTML application](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/). The [V2 documentation and browser verifier](reproducibility/2026-12-dgig-explorer-v2/README.md) give the two worked examples, custom CSV schema, exact first-event and overlap outputs, exports, and bounded local test results. The [tested HTML snapshot](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/blob/507a8c0950dc8a6bf3701737025e90bd88491b2c/docs/index.html) is immutable. The interface uses no Python, server or data upload. Scientific reproduction remains separate.


### Explorer V3 — engineering workflow (8 December 2026)

[Open Explorer V3](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/). The [tested standalone HTML snapshot](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/blob/5ed00f06bb9b6128f8a057eaf8b11715cf47a85d/docs/index.html) has Git blob `96b89aa7db874ad070f6eb22b28482e51d112c34` and SHA-256 `9605706dfaadeb9425827cd77da55bb367b8270833c141807722cb522c3f2f7c`.

Four-step workflow: select a worked example or import an aligned CSV, specify threshold and justified error bounds, review a plain-language pair-specific outcome, and export evidence. The mapped importer accepts 2–2,000 rows, comma/semicolon/tab separators, 7–256 columns and up to 2 MB, with distinct explicit mappings of shared numeric time and six temperature columns. Confirm alignment and units before applying. Minutes or seconds are supported at two decimal places; the exact-template editor remains minute-based. The tool rejects invalid selected fields, duplicate/nonincreasing times, excessive precision and oversized tables instead of repairing or truncating them. Original numeric rows, mapping provenance and the complete selected coordinate witness remain in JSON/CSV; a readable text report is added. No data upload, interpolation or automatic alignment.

Local Chromium regression: 3,100 enumerated exact first-event cases and 55,566 nested-menu configurations passed. Thirty additional checks passed, including 2,000 rows and a complete 4,000-coordinate witness, invalid input preservation, mapped seconds, report export, desktop/mobile layout and zero script exceptions or external requests. Arithmetic functions unchanged except the display of the declared time unit in coordinate labels. These are synthetic software tests, not a physical controller validation or an independent usability study.

V3 remains a two-history, conditional interval-box explorer. A separated pair does not prove global identifiability, justify sensor removal, or certify operational safety. The research-stage D(W) extension is not implemented. No scientific result, manuscript, license, or private data release was changed. The immutable V2 snapshot and its verifier remain available above.


### Explorer V3.1 — guided engineering training (8 December 2026)

[Start the seven-scenario training lab](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/#trainingLab). The [tested immutable HTML](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/blob/b595b1771f433ad65dcf7a3bf78100fd845f9763/docs/index.html) has blob `b978e46b18f83cb386b1e04e9de4a83977872bd0` and SHA-256 `bc0721e7584b33d9a38cb19d112f5aaf8e97e40be1d73ffa38e7e36f131ab523`.

The training lab presents two existing synthetic histories and seven complete settings: base sensor, latest extra sample, full extra history, equality at the input-error boundary, persistent ambiguity, inconclusive reference labels, and early censoring. Select a scenario, load its parameters, then compare the expected training explanation with the live engineering review. A complete input table, expected results, CSV downloads and instructions for applying the tool to aligned measurements are included. The V3 scientific engine is unchanged.

Local Chromium: 68 additional checks against an independent exact Fraction calculation and exhaustive binary-event enumeration for the seven presets; prior 3,100 event-set cases, 55,566 nested-menu configurations and 30 V3 importer/export checks passed. Desktop and mobile display inspected. These are software and synthetic training checks, not independent human usability testing or physical validation. The app implements only a bounded pair-specific level-event screen, not the full research optimization or D(W). No new license, scientific results, or private measured data release.


### Explorer V3.2 — Excel template and local workbook intake (8 December 2026)

[Open the Excel template panel](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/#excelLab). The [tested immutable HTML](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/blob/b8eb68d3a7a949c2c4be83c06050e117f03c4b16/docs/index.html) has blob `0470f47862be6f572798cf05d9366684b962d5bc` and SHA-256 `b09926566f48def51cafc49c1c84662cb4855a27a2f6004515f8ccccb28051e1`. The built-in **Download Excel template (.xlsx)** control produces the genuine workbook (SHA-256 `ed27cab3a4b58da8c3b085edf52b7b60014649410eb89ddec817c9cf912873e2`) with Readings and Start Here sheets, synthetic inputs and expected teaching results.

Keep Readings and the seven headers; replace the example with 2–2,000 complete aligned numeric rows, elapsed minutes and Celsius, no formulas, no dates or macros, at most two meaningful decimal places, General or plain Number formatting. Upload the template, inspect the preview, confirm alignment and units, and apply. Set threshold and both error bounds separately. The workbook is parsed locally using bounded ZIP/OOXML intake and native browser decompression; older browsers and unsupported Excel variants can use CSV UTF-8 instead. No server upload, rounding, resampling or fabricated readings. A rejected import leaves the previous accepted analysis active.

Local Chromium: 75 Excel checks including 20 refusal fixtures, exact download/reimport, 2,000 rows and 4,000-coordinate witness, provenance and export, mobile layout and zero external requests or script errors. The earlier 3,100 first-event, 55,566 menu, 30 CSV workflow and 68 tutorial checks were rerun successfully. The V3.1 scientific computation is unchanged. These tests do not establish all Excel implementations, independent human usability, or plant safety.


## Ghassan_Malkawi — current public research companions (December 2026)

[Browse the named research companion directory](Ghassan_Malkawi/README.md): window-label guarantees, finite mathematical conformance, a constructed joint-prefix example, conditional sampled-order checks, offline source-gate tests, and source components for the existing Explorer V3.2. The companion contains synthetic examples and inspectable code, not the private manuscript, restricted measurements or a full empirical replay. Existing rights and scientific scope are unchanged.


### Explorer V4 — research-title interface and finite teaching labs (13 December 2026)

[Open the browser application](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/Ghassan_Malkawi/) or download the [standalone HTML](Ghassan_Malkawi/explorer_v4/index.html). The self-contained English application retains the V3.2 pair-specific threshold engine, Excel/CSV import and exports, and adds finite teaching tools for common-rule compatibility, window label-evidence minimization D(W), and conditional sampled-order bounds. The new labs are separate from the manuscript's recorded-data analyses. A fresh offline Chromium smoke test checked the research-title-only heading, default 0.150 K radius, joint example 2/4 compatible combinations, window example D(2)=2 and D(0)=6, byte-identical Excel download and reimport, mobile width, and no page errors or external HTTP requests. These are bounded software checks, not physical validation, full raw-data reproduction or deployment certification. The V3.2 source mirror and historical commit remain unchanged. The new public HTML SHA-256 is `678900585699f7ab9b7f33c14eeb5ec1c63ef786d8223f441409d89bf955f559`. Rights and source-data restrictions remain unchanged.
