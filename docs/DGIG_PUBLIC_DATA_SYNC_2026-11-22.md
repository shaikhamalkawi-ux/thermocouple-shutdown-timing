# DGIG public-data and manuscript sync — 22 November 2026

This is a provenance and **derived-result presentation** update to the existing DGIG repository. It does **not** alter the earlier pinned Weber or event-lead source-code snapshots, their algorithms, or their source-file fingerprints. The corresponding manuscript is an unsigned author-review candidate, not a journal-accepted or submitted article.

## Public material

| Resource | Contents | Verification scope |
| --- | --- | --- |
| [Manuscript-facing summary](../results/dgig_recorded_trace_summary_2026-11.csv) | 25 values already printed in the DGIG engineering manuscript (Weber and exploratory Chile); denominator and scope for each | Transcribed and cross-checked with the published manuscript and rounded ledgers; **not** an independent Chile source replay |
| [Weber dependent-pair ledger](../results/primary_same_level_r10.csv) | 24 rounded alternative-channel comparisons | Rounded results, not source samples |
| [D50 ledger](../results/d50_blocked_r10.csv) | Two D50 held-out results and censored-event statuses | Rounded results, not source samples |
| [Source-only Weber scripts](../reproducibility/2026-11/README.md) | SHA-256 input admission and replay instructions | Requires independently obtained Weber V2 source data |
| [Joint early-event certificate](../reproducibility/2026-11-event-lead/README.md) | Reproduction scripts, conditional-grid results and fingerprints | Assumed error boxes, not physical uncertainty validation |
| [Summary checker](../scripts/check_manuscript_sync.py) | Cross-check 25 manuscript values, 24 rounded Weber cases, 2 D50 rows and Chile category arithmetic | Machine-readable **table consistency** only |

Use `python scripts/check_manuscript_sync.py` after checking out this repository. The existing CI also runs the synthetic event-operator tests, the rounded primary/D50 ledger checker and the source-only event-lead regression checks. None of these CI commands reproduces the complete paper from all third-party raw data.

## Official source records

- **Weber V2:** https://doi.org/10.17632/3pp86gdvh4.2 — packed-bed source data, CC BY 4.0 as identified in the public dataset. Original raw files remain at the source, not mirrored here.
- **Chile copper-slag source:** https://doi.org/10.17632/j37x6ptpk2.1 — separate experimental dataset; the 168 paired results here concern an *imported mathematical event rule*, not a reconstructed Chile controller command. The exploratory companion source-code package remains outside the public repository pending rights review.
- **NIST:** original laboratory observations are linked in the paper and original scientific sources; no original NIST sample series is uploaded here.
- **PCM-TES:** https://doi.org/10.5281/zenodo.21474365 — source archive and original authors' terms apply; no original PCM records are copied here.
- **KIT VESPA:** https://doi.org/10.35097/byayp53e2q6ns3z3 — source CC BY-NC 4.0; not rehosted here.

## Scope and legal boundaries

The six Weber heating runs are six physical units from **one apparatus**; the 24 alternative-channel comparisons are dependent. Chile's four physical records contribute 168 *dependent* ordered pair–run comparisons. The reported first crossings are reconstructed mathematical events except where a separate heater-off command is explicitly described as logged. There was **no physical substitution-controlled heater shutdown**, prospective operational safety assessment or measured net-energy savings.

No raw measurements, controlled source archives, private correspondence, unsigned manuscripts, journal PDFs, third-party helper scripts or unreleased contributor code are published in this sync. GitHub visibility is not a general software-reuse license; authorship, rights and software DOI are still unresolved. The file catalog must not be interpreted as a complete public raw-data deposit.
