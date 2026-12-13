# Ghassan_Malkawi — DGIG public research companions

This named directory collects inspectable research code and synthetic teaching examples for DGIG. The repository remains under its existing owner account; the path is not a GitHub username change or an authorship/licence determination.

## Latest companions
- `window_guarantee/`: original deterministic finite checks of the research-stage window label-disclosure certificate D(W) and its exact age/one-scalar, zero-radius interval-cover case. These are development checks, not a new physical validation or a claim of theorem priority.
- `finite_conformance/`: original deterministic small-model checks spanning propositions 1–12 and the joint-path projection counterexample; compare stdout JSON with `expected_results.json`. Finite tests do not replace general proofs.
- `worked_examples/`: constructed common-rule compatibility example, verified by monotone-map enumeration and the order criterion. No measured data.
- `sampled_order/`: conditional first-transition bracket illustration and synthetic checks. No PaSTS records, calibrated offset, or physical event-order claim.
- `source_gate/`: portable offline CSV inventory and tests adapted from source-intake code; structure never authenticates a controller event. Private storage configuration and acquired records are omitted.
- `explorer_v32/`: source components, original synthetic XLSX/CSV examples and software test scripts for the existing V3.2 application. Run `python build_app.py` first; the generated `index.html` is byte-identical to the already-published app. Browser tests require Playwright and an appropriate Chromium installation. The workbook builder documents the original artifact-tool workflow, but the supplied exact workbook is the input for byte-identical HTML rebuild.

[Launch the existing Explorer V3.2](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/#excelLab). The live app is a bounded pair-specific tool, not a D(W) solver, full-paper reproduction, or safety certificate.

Run the standard-library verifiers with Python 3.11+: `python window_guarantee/check_window_evidence.py`, `python window_guarantee/check_2d.py`, `python finite_conformance/verify_small_models.py`, `python worked_examples/check_joint_example.py`, `python sampled_order/check_interval_order.py`, and `python source_gate/test_inventory.py`.

The code and teaching examples are made available for scholarly inspection under the existing repository's release boundaries. Public visibility grants no new general software reuse licence. No unpublished manuscript, private review files, raw measurements, third-party datasets, publisher PDFs, private correspondence, or full private evidence ledgers are included. The mathematical development and publication approval remain distinct; no claim of independent field validation, full raw-data reproduction, acceptance, or DOI is made. See the repository's source-access and licence-status documentation.


## Current Explorer V4

[Open the application](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/Ghassan_Malkawi/) or [download the self-contained HTML](explorer_v4/index.html). The additional finite teaching labs cover common-rule compatibility, D(W) window label requirements and conditional sampled-order bounds. They do not constitute new measured results or full physical validation. The earlier V3.2 source is preserved for reproduction. See the main repository README for scope and software smoke-test results.
