"""95% t-intervals for the window means of the 1.80 mm time-step comparison.

Each cycle in a window is treated as an approximately independent sample. The
solver is deterministic, so an interval shows how far the observed
cycle-to-cycle scatter can move a window mean. It is not a sampling error.
"""
import csv
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import fmean, stdev


ROOT = Path(__file__).resolve().parent
LABELS = ("2p18", "1p09")
WINDOWS = ((1, 20), (1, 10), (11, 20), (11, 15), (16, 20))
# Two-sided 95% Student-t quantiles t(0.975, df).
T975 = {4: 2.7764451051977934, 9: 2.262157162798205, 19: 2.0930240544083087}
OUTPUT = ROOT / "pattern/window_intervals.csv"


def load(label, receipts):
    path = ROOT / "inputs" / label / "p0_cycles.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != receipts[label]["cycles"]["sha256"]:
        raise ValueError(f"SHA-256 mismatch in {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8", newline="") as stream:
        return [1e6 * float(row["relative_displacement_m"]) for row in csv.DictReader(stream)]


def interval(values):
    spread = stdev(values)
    return fmean(values), spread, T975[len(values) - 1] * spread / sqrt(len(values))


def lag1(values):
    mean = fmean(values)
    deviations = [value - mean for value in values]
    return sum(a * b for a, b in zip(deviations, deviations[1:])) / sum(d * d for d in deviations)


def main():
    receipts = json.loads((ROOT / "inputs/provenance.json").read_text(encoding="utf-8"))
    coarse, fine = (load(label, receipts) for label in LABELS)
    rows = []
    for start, end in WINDOWS:
        a, b = coarse[start - 1:end], fine[start - 1:end]
        series = {"2p18": a, "1p09": b, "1p09_minus_2p18": [y - x for x, y in zip(a, b, strict=True)]}
        row = {"window": f"c{start:02d}_{end:02d}", "first_cycle": start, "last_cycle": end}
        for name, values in series.items():
            mean, spread, half = interval(values)
            row |= {f"mean_{name}_um": mean, f"sd_{name}_um": spread, f"ci95_half_{name}_um": half}
        rows.append(row)

    with OUTPUT.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print("cycles   2.18 us            1.09 us            1.09 - 2.18 (paired)")
    for row in rows:
        cells = [f"{row[f'mean_{n}_um']:8.1f} +/- {row[f'ci95_half_{n}_um']:5.1f}"
                 for n in ("2p18", "1p09", "1p09_minus_2p18")]
        print(f"{row['first_cycle']:2d}-{row['last_cycle']:2d}   " + "   ".join(cells))
    print(f"lag-1 autocorrelation, cycles 1-20: 2.18 us {lag1(coarse):+.2f}, 1.09 us {lag1(fine):+.2f}")
    print(f"cycle 1: {coarse[0]:.1f} vs {fine[0]:.1f} um, "
          f"relative difference {100 * (fine[0] - coarse[0]) / abs(coarse[0]):+.1f}%")
    print(f"Wrote {OUTPUT.relative_to(ROOT.parent.parent)}")


if __name__ == "__main__":
    main()
