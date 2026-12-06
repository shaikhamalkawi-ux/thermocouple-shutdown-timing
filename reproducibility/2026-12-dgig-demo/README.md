# DGIG first-event certificate explorer

A self-contained, synthetic demonstration of bounded first-event feasibility and fixed-pair observation-box overlap in thermal-storage records. No original industrial measurements are included in this directory.

## Open the example

- [Standalone browser app source](../../docs/index.html): download the raw HTML file and open it in any modern browser. It needs no packages, account, external JavaScript or server.
- [Launch the public HTML website](https://shaikhamalkawi-ux.github.io/thermocouple-shutdown-timing/). [GitHub Pages deployment](https://github.com/shaikhamalkawi-ux/thermocouple-shutdown-timing/actions/runs/47639505166) completed successfully on 6 December 2026. Standalone HTML remains available if browser access fails.
- [Synthetic input data](example_inputs.csv), six rows across two constructed scenarios.
- Independent exact-rational verification: `python verify_demo.py` (Python 3 standard library).

Default threshold: 80 °C, independent input and reference error radii: 0.35 K. Case A crosses after the initial sample; Case B has no crossing by minute 20. Base and latest-extra observations overlap. In the first scenario, the full extra history has a 1.00 K maximum gap, so it separates the pair at 0.35 K. At 0.50 K the closed boxes touch and the pair overlaps. In the second scenario the full-history gap is 0.40 K, so ambiguity persists at 0.35 K.

The displayed exact pair test is max component gap ≤ 2d, with the strict reference margin e < u. First-event candidates are computed separately for the known threshold. The demo is a pedagogical specialization of the manuscript's finite-record results, not a controller design or safety guarantee, and does not reproduce any industrial outcome. It has no hidden inputs or fitted parameters. The CSV was constructed solely for this demonstration and does not describe a real plant.

## Existing research materials and release boundaries

The [repository README](../../README.md) describes the existing Weber reproduction scripts and source-derived ledgers. See [source-access register](SOURCE_ACCESS.md) for additional original-source locators. The full research manuscript, its supplement, restricted raw data, private correspondence and mixed research archives are not being released here. No assertion of complete NV49 raw-data replay, software DOI, publication acceptance, or new license is made.
