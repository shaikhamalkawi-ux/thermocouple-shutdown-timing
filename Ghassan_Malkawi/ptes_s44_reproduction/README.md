# PTES expanded precision and whole-box event-window certificates (S44)

This companion makes the source-only reconstruction, precision-design and timing-certificate code inspectable. It includes **no original or derived measurement rows, raw CSVs, private evidence ledgers, manuscript files or third-party PDFs**. All numerical records are regenerated locally from authorized inputs.

## Inputs and provenance

`sources.json` pins four original PTES CSVs (Dronninglund 2014; Hoje Taastrup 2023–2025) by provider repository, commit, Git blob, byte size, SHA-256, row counts, timestamps and expected projection-body SHA-256. Obtain the files from the respective provider under the provider's conditions. The combined source row count is 209,232, and the source size is about 176 MB. The release does not change the original data licence or grant a general software-reuse licence.

- [Dronninglund source repository](https://github.com/PitStorages/DronninglundData/tree/f5e8f446fc876b3cad048cb3628dd78d35db0f3e)
- [Hoje Taastrup source repository](https://github.com/PitStorages/HojeTaastrupData/tree/b189595b6b7fc6cad816ba852d87235d7fe4d98f)

## Reproduction

In a fresh checkout of this directory, use Python 3.13.5 and NumPy 2.3.5 (the verification run used zlib 1.3.1). The scripts require no private archive or data-download credentials. Do not run Python with optimization (`-O`), which disables verification assertions.

```sh
python -m pip install -r requirements.txt
python test_prepare_sources.py
# Use the four exact files already obtained from their providers, or request download:
python prepare_sources.py --raw-dir raw --download
python replay.py
```

The intake script checks byte identities, original clocks, episode admission counts and exact body hashes of all four regenerated projections. `replay.py` reconstructs the expanded panel, enumerates the locked design menu, computes the whole-box event windows, and compares 26 scientific output files against the expected SHA-256 values in `expected_outputs.json`. Run in a fresh directory (the runner refuses nonempty output directories). Keep the generated `raw`, `source_projection`, `results` and `timing_results` directories local and do not publish their contents. This is deterministic computation on source-registered inputs, not an independent human or field validation, or a rerun of all other manuscript sections.

## Verification status

The source-only computation modules were run against all four previously verified source projections, without their private historical parent ledgers: **26/26 scientific output SHA-256 values match** the locked precision and timing results. The timing QA recorded 263,350 induced-subgraph checks and 74,887 nonzero-obstruction point checks, all passing. The new original-CSV intake helper has been tested on constructed cases; its fresh complete provider-file download and raw-intake run is not claimed here. The historical source identity verification and individual-record attestations remain in the controlled archive. Release of that archive to reviewers is subject to source rights and author authorization. The source-only route does not reproduce other campaign analyses or grant a new licence.
