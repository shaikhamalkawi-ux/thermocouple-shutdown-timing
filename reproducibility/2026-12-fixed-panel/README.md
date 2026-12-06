# DGIG fixed-panel event-certificate verification

Public source-only companion to the controlled NV49 S41/S42 analysis. This is a focused mathematical verifier, not the full industrial raw-data replay.

- [Interactive HTML application](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/) — synthetic worked example, no Python installation.
- `fixed_panel_certificate.py` — exact-rational comparison of observation-box overlap and strict opposing reference margins, including all eight channel-history menus.
- `fixed_panel_summary.csv` — aggregate fixed-panel counts copied from the archived full-prefix summary (no per-witness identities, timestamps or measurement values). At hypothetical input and reference radii of 0.35 K, 72 of 982 dependent witnesses retain full-history overlap. These are counts, not independent physical trials or an estimated failure probability.
- Original source locators: [source-access register](../2026-12-dgig-demo/SOURCE_ACCESS.md).

Run with Python 3, standard library only:

    python fixed_panel_certificate.py --self-test

With an independently authorized exact witness ledger matching the archived schema, run:

    python fixed_panel_certificate.py --ledger /path/to/authorized/full_prefix_witnesses.csv --input-radius 0.35 --reference-radius 0.35

Expected fields: site, base_gap_exact, history_gaps (JSON with near, mid and deep exact values), positive_margin_exact, negative_margin_exact, initial_margin_exact, history_missing. An incomplete history is rejected. The tool assumes prior admission and correctly constructed margins, not a fresh search or validation of sensor accuracy.

Private verification of this public tool: 6 boundary checks and 2727 synthetic nested-menu implications passed. Against the controlled 982-row ledger, 40 aggregate comparisons with the archived summary passed. The public summary does not contain enough information to rerun that private check. It records separable counts, whereas the tool reports certified overlaps at the specified radii. At the fixed original radius, the two are complementary for the admitted complete strict-label panel.

No raw measurements, private correspondence, unpublished manuscript, or restricted source records are included. Public visibility does not establish an open-source license; no new reuse rights, software DOI, physical intervention or independent experimental validation are claimed.
