"""Check the published contact study against its original per-cycle solver output."""
import csv
import hashlib
import json
from math import isclose
from pathlib import Path
from statistics import fmean


ROOT = Path(__file__).resolve().parent
DIRECTION_FLOOR_UM = 0.05
CYCLES = {"2p18": 20, "1p09": 20, "2p18-prior": 10, "1p90": 6}
WINDOWS = {(1, 10), (11, 15), (16, 20), (11, 20), (1, 20)}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def check_file(path, expected_hash):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    check(digest == expected_hash, f"SHA-256 mismatch in {path.relative_to(ROOT)}")


def check_value(row, key, expected):
    actual = float(row[key])
    check(isclose(actual, expected, rel_tol=0, abs_tol=1e-8),
          f"{key}: published {actual}, recomputed {expected}")


def sign(value):
    if abs(value) <= DIRECTION_FLOOR_UM:
        return 0
    return 1 if value > 0 else -1


def main():
    receipts = json.loads((ROOT / "inputs/provenance.json").read_text(encoding="utf-8"))
    series = {}
    for label, count in CYCLES.items():
        record = receipts[label]
        inputs = ROOT / "inputs" / label
        data = inputs / "p0_cycles.csv"
        check_file(data, record["cycles"]["sha256"])
        check_file(inputs / "common.json", record["common_sha256"])
        check_file(inputs / "mode.json", record["mode_sha256"])
        rows = read_csv(data)
        check([int(row["period_index"]) for row in rows] == list(range(count)),
              f"{label}: incorrect period sequence")
        series[label] = [1e6 * float(row["relative_displacement_m"]) for row in rows]

    prior = (ROOT / "inputs/2p18-prior/p0_cycles.csv").read_bytes()
    replay = (ROOT / "inputs/2p18/p0_cycles.csv").read_bytes()
    check(replay.startswith(prior), "The ten-cycle replay prefix differs")

    audit = read_csv(ROOT / "audit/cycles.csv")
    for label in ("2p18", "1p09"):
        rows = [row for row in audit if row["case"] == receipts[label]["case"]]
        check([int(row["cycle"]) for row in rows] == list(range(1, 21)),
              f"{label}: incomplete independent audit")
        for row, expected in zip(rows, series[label], strict=True):
            check_value(row, "dx_um", expected)

    reference = read_csv(ROOT / "audit/reference-1p90.csv")
    check([int(row["cycle"]) for row in reference] == list(range(1, 7)),
          "Incomplete 1.90 mm reference")
    for row, expected in zip(reference, series["1p90"], strict=True):
        check_value(row, "dx_um", expected)

    summaries = read_csv(ROOT / "pattern/paired_windows.csv")
    bounds = [(int(row["first_cycle"]), int(row["last_cycle"])) for row in summaries]
    check(len(bounds) == len(WINDOWS) and set(bounds) == WINDOWS, "Missing comparison windows")
    for row, (start, end) in zip(summaries, bounds, strict=True):
        coarse, fine = (series[label][start - 1:end] for label in ("2p18", "1p09"))
        differences = [b - a for a, b in zip(coarse, fine, strict=True)]
        coarse_mean, fine_mean = fmean(coarse), fmean(fine)
        delta = fine_mean - coarse_mean
        check_value(row, "mean_dx_2p18_um", coarse_mean)
        check_value(row, "mean_dx_1p09_um", fine_mean)
        check_value(row, "fine_minus_coarse_mean_um", delta)
        check_value(row, "abs_difference_in_means_um", abs(delta))
        check_value(row, "abs_relative_difference_vs_2p18_percent",
                    100 * abs(delta) / abs(coarse_mean))
        check_value(row, "mean_paired_abs_difference_um", fmean(map(abs, differences)))
        check_value(row, "opposite_direction_cycles",
                    sum(sign(a) * sign(b) < 0 for a, b in zip(coarse, fine, strict=True)))
    print("Verified four native CSV files, the exact replay, independent cycles, and five window summaries.")


if __name__ == "__main__":
    main()
