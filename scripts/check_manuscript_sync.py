"""Check printed DGIG manuscript summary against public rounded ledgers.

Presentation/integrity checks ONLY: this script is NOT a new raw-data replay,
controller validation or an independent statistical reproduction.
"""
import csv
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def verify():
    ledger = load_csv(ROOT / "results/primary_same_level_r10.csv")
    d50 = load_csv(ROOT / "results/d50_blocked_r10.csv")
    summary = load_csv(ROOT / "results/dgig_recorded_trace_summary_2026-11.csv")
    vals = {(r["study"], r["metric"]): Decimal(r["value"]) for r in summary}
    assert len(vals) == len(summary) == 25, "Duplicated or missing summary metrics"
    assert len(ledger) == 24 and len(d50) == 2
    assert vals["Weber", "physical_heating_runs"] == 6
    assert vals["Weber", "alternative_sensor_run_comparisons"] == len(ledger)
    assert vals["Chile", "dependent_pair_run_comparisons"] == 168
    assert vals["Chile", "RMSE_better_event_error_worse"] + vals["Chile", "both_errors_better"] + vals["Chile", "RMSE_worse_event_error_better"] + vals["Chile", "both_errors_worse"] == 168
    assert vals["Chile", "conflicts_with_supported_full_record"] <= vals["Chile", "conflicts_with_supported_event_history"] <= vals["Chile", "bracket_separated_conflicts"] <= vals["Chile", "RMSE_better_event_error_worse"]
    assert vals["Weber", "affine_RMSE_better_event_error_worse"] == 6
    assert vals["Weber", "right_censored_first_crossings"] == 2
    nearest = [Decimal(x["lead_vs_recorded_action_min_rounded"]) for x in ledger if x["sensor"] == "TR404-085d"]
    assert len(nearest) == 6
    assert min(nearest) == vals["Weber", "minimum_first_crossing_lead_vs_logged_off"]
    assert max(nearest) == vals["Weber", "maximum_first_crossing_lead_vs_logged_off"]
    for row in d50:
        key = f"Test{row['test']}_RMSE_reduction"
        assert vals["Weber", key] == Decimal(row["rmse_reduction_percent_rounded"])
        assert row["first_event_status"] == "right_censored"
    return len(summary), len(ledger), len(d50)


if __name__ == "__main__":
    a, b, c = verify()
    print(f"PASS: {a} manuscript summary values; {b} rounded Weber rows; {c} D50 rows")
    print("Integrity checks only; original source data are not bundled or re-analyzed")
