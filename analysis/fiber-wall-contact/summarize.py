"""Summarize full magnetic periods from the patched Swing diag.txt (SI units)."""
import argparse
import csv
import sys
from pathlib import Path

import numpy as np


FIELDS = ("t", "massCx", "relativeDisp", "outerNormalN", "innerNormalN",
          "minOuterGapM", "minInnerGapM")


def contact_time(t, gaps, threshold, *, include_equality):
    """Integrate the time with either signed gap below the chosen threshold.

    Interpolate each wall gap separately inside each accepted step. The duration
    of contact is the complement of the intersection of the two free intervals.
    """
    lo = np.zeros(len(t) - 1)
    hi = np.ones(len(t) - 1)
    for gap in gaps:
        y0, y1 = gap[:-1], gap[1:]
        slope = y1 - y0
        constant = slope == 0
        blocked = (y0 <= threshold) if include_equality else (y0 < threshold)
        hi[constant & blocked] = 0
        moving = ~constant
        crossing = np.zeros_like(slope)
        crossing[moving] = (threshold - y0[moving])/slope[moving]
        rising, falling = slope > 0, slope < 0
        lo[rising] = np.maximum(lo[rising], crossing[rising])
        hi[falling] = np.minimum(hi[falling], crossing[falling])
    free_fraction = np.clip(hi - lo, 0, 1)
    return np.dot(np.diff(t), 1 - free_fraction)


def cycle_metrics(trace, frequency_hz, activation_distance_m):
    t = trace["t"]
    if (t.size < 2 or abs(t[0]) > 1e-12 or np.any(np.diff(t) <= 0)
            or not all(np.isfinite(trace[name]).all() for name in FIELDS)):
        raise ValueError("Expected finite diagnostics from t=0 with increasing accepted times")
    if frequency_hz <= 0 or activation_distance_m <= 0:
        raise ValueError("Frequency and activation distance must be positive")
    period = 1/frequency_hz
    n_cycles = int(np.floor(frequency_hz*t[-1] + 1e-10))
    rows = []
    for k in range(n_cycles):
        start, end = k*period, (k+1)*period
        interior = (t > start) & (t < end)
        tt = np.r_[start, t[interior], end]
        def segment(field):
            y = trace[field]
            return np.r_[np.interp(start, t, y), y[interior], np.interp(end, t, y)]
        outer, inner = segment("minOuterGapM"), segment("minInnerGapM")
        disp, cx = segment("relativeDisp"), segment("massCx")
        rows.append(dict(
            cycle=k+1, t_begin_s=start, t_end_s=end,
            lab_displacement_m=cx[-1]-cx[0], relative_displacement_m=disp[-1]-disp[0],
            load_band_fraction=contact_time(tt, (outer, inner), activation_distance_m,
                                            include_equality=False)/period,
            geometric_contact_fraction=contact_time(tt, (outer, inner), 0.0,
                                                    include_equality=True)/period,
            peak_outer_normal_N=segment("outerNormalN").max(),
            peak_inner_normal_N=segment("innerNormalN").max(),
            min_outer_gap_m=outer.min(), min_inner_gap_m=inner.min()))
        for side, gap in (("outer", outer), ("inner", inner)):
            rows[-1][side+"_band_fraction"] = contact_time(
                tt, (gap,), activation_distance_m, include_equality=False)/period
            rows[-1][side+"_geometric_fraction"] = contact_time(
                tt, (gap,), 0.0, include_equality=True)/period
    return rows


def read_diag(path, band):
    with Path(path).open(encoding="utf-8-sig") as stream:
        names = stream.readline().lstrip("#").split()
        audit = ("maxPen", "physicalPen", "acceptedStep")
        selected = FIELDS + audit
        x = np.loadtxt(stream, usecols=[names.index(k) for k in selected], ndmin=2)
    data = dict(zip(selected, x.T))
    accepted = data["acceptedStep"]
    if len(accepted) < 2 or accepted[0] != 0 or np.any(accepted[1:] != 1):
        raise ValueError("Missing initial row or unaccepted steps")
    gap = np.minimum(data["minOuterGapM"][1:], data["minInnerGapM"][1:])
    # Two independent production assembly outputs must agree with the new
    # geometry reconstruction. Initial-state legacy diagnostics are placeholders.
    np.testing.assert_allclose(np.maximum(0, band-gap), data["maxPen"][1:], atol=1e-13)
    np.testing.assert_allclose(np.maximum(0, -gap), data["physicalPen"][1:], atol=1e-13)
    for side in ("Outer", "Inner"):
        force = data[side.lower()+"NormalN"]
        gap = data["min"+side+"GapM"]
        if np.any(force < 0) or np.any((gap > band+1e-13) & (force > 1e-14)):
            raise ValueError(f"Inconsistent {side.lower()} wall load outside activation band")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("diag", type=Path)
    parser.add_argument("--frequency-hz", type=float, default=3.5)
    parser.add_argument("--activation-m", type=float, default=5e-5)
    args = parser.parse_args()
    rows = cycle_metrics(read_diag(args.diag, args.activation_m), args.frequency_hz, args.activation_m)
    if not rows:
        parser.exit(1, "No complete drive period.\n")
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
