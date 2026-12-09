"""Geometry-only contact-onset check on a previously computed, contact-free P0 trajectory.

For a straight concentric channel along x, the node radius is hypot(y,z).
With channel mid-radius M fixed and half-width h, the two physical clearances are
h - [M - rho_min + a] and h - [rho_max - M + a], where a is the rod radius.
The solver's penalty activates below its positive activation distance. This
test predicts first activation on sampled states; it predicts neither forces
nor the trajectory after a wall acts.
"""
import argparse
import json
import math
from itertools import groupby
from pathlib import Path


def read_nodes(stream, vertices, centered_initial_radius=None):
    """Read simDER's contiguous (t, x, y, z) vertex blocks, in metres."""
    if vertices < 2:
        raise ValueError("expected at least two vertices")
    rows = (tuple(map(float, line.split())) for line in stream
            if line.strip() and not line.lstrip().startswith("#"))
    for frame_index, (time, block) in enumerate(groupby(rows, key=lambda row: row[0])):
        # The headless fork first writes nodes after step 1. P0's "free" initial
        # straight rod has every node at the known channel mid-radius.
        if frame_index == 0 and time > 0 and centered_initial_radius is not None:
            yield 0.0, centered_initial_radius, centered_initial_radius
        radii = [math.hypot(y, z) for _, _, y, z in block]
        if len(radii) != vertices:
            raise ValueError(f"expected {vertices} vertices at {time}, got {len(radii)}")
        if not all(map(math.isfinite, radii)):
            raise ValueError("nonfinite vertex radius")
        yield time, min(radii), max(radii)


def read_diagnostics(stream, mid, full_gap, radius):
    """Invert the same signed clearances saved for every accepted step."""
    columns = next(stream).lstrip("#").split()
    indices = [columns.index(name) for name in ("t", "minInnerGapM", "minOuterGapM")]
    for line in stream:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = line.split()
        t, inner_gap, outer_gap = [float(fields[i]) for i in indices]
        yield t, mid - full_gap / 2 + radius + inner_gap, mid + full_gap / 2 - radius - outer_gap


def walls(inner, outer):
    if inner and outer:
        return "both"
    if inner:
        return "inner"
    if outer:
        return "outer"
    return None


def diagnose(frames, mid, radius, activation, reference_gap, candidate_gaps, step):
    tol = 1e-12  # coordinate roundoff in metres for equality at a wall
    if not all(math.isfinite(v) and v > 0 for v in (mid, radius, reference_gap, step)):
        raise ValueError("positive finite lengths and step are required")
    if not math.isfinite(activation) or activation < 0:
        raise ValueError("activation must be finite and nonnegative")
    for width in [reference_gap, *candidate_gaps]:
        if not math.isfinite(width) or width < 2 * radius - tol or width >= 2 * mid:
            raise ValueError("gap must admit the rod between two finite-radius walls")
    predictions = [dict(full_gap_mm=g * 1000, first_activation_time_s=None,
                        first_activation_wall=None) for g in candidate_gaps]
    extrema = [-math.inf, -math.inf]
    previous = None
    n = 0
    for t, lo, hi in frames:
        if not all(map(math.isfinite, (t, lo, hi))) or not 0 <= lo <= hi + tol:
            raise ValueError("nonfinite or misordered time/radial extrema")
        if previous is None:
            if t != 0:
                raise ValueError("expected the initial centered frame at t=0")
            if abs(lo - mid) > tol or abs(hi - mid) > tol:
                raise ValueError("first frame does not match centered initial rod")
        elif not math.isclose(t - previous, step, rel_tol=1e-5, abs_tol=1e-11):
            raise ValueError(f"missing or nonuniform accepted step at {t:g} s")
        inner = mid - lo + radius
        outer = hi - mid + radius
        extrema = [max(extrema[0], inner), max(extrema[1], outer)]
        if max(inner, outer) + activation > reference_gap / 2 + tol:
            raise ValueError("reference trajectory reached the penalty band")
        for gap, item in zip(candidate_gaps, predictions):
            if item["first_activation_time_s"] is None:
                side = walls(inner + activation > gap / 2 + tol,
                             outer + activation > gap / 2 + tol)
                if side:
                    item.update(first_activation_time_s=t, first_activation_wall=side)
        n += 1
        previous = t
    if n < 2:
        raise ValueError("at least two time frames required")
    threshold = max(extrema)
    return dict(frames=n, until_s=previous, step_s=step,
                physical_half_gap_threshold_mm=1000 * threshold,
                activation_half_gap_threshold_mm=1000 * (threshold + activation),
                activation_full_gap_threshold_mm=2000 * (threshold + activation),
                limiting_wall=walls(extrema[0] >= threshold - tol, extrema[1] >= threshold - tol),
                outer_activation_half_gap_mm=1000 * (extrema[1] + activation),
                inner_activation_half_gap_mm=1000 * (extrema[0] + activation),
                predictions=predictions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trajectory", type=Path)
    parser.add_argument("--input", choices=["nodes", "diag"], default="diag")
    parser.add_argument("--vertices", type=int, help="vertices per simDER node dump (required for nodes)")
    parser.add_argument("--step-s", type=float, required=True, help="every accepted step must be present")
    parser.add_argument("--reference-gap-mm", type=float, required=True)
    parser.add_argument("--gap-mm", type=float, nargs="*", default=[], help="candidate full radial gap(s)")
    parser.add_argument("--mid-radius-mm", type=float, default=6.5)
    parser.add_argument("--rod-radius-mm", type=float, default=0.5)
    parser.add_argument("--activation-mm", type=float, default=0.05)
    args = parser.parse_args()
    mid, reference, radius, band = [v / 1000 for v in (args.mid_radius_mm,
                                     args.reference_gap_mm, args.rod_radius_mm, args.activation_mm)]
    with args.trajectory.open(encoding="utf-8-sig") as f:
        if args.input == "nodes":
            if args.vertices is None:
                parser.error("--vertices is required with --input nodes")
            frames = read_nodes(f, args.vertices, centered_initial_radius=mid)
        else:
            frames = read_diagnostics(f, mid, reference, radius)
        output = diagnose(frames, mid, radius, band, reference,
                          [g / 1000 for g in args.gap_mm], args.step_s)
    print(json.dumps(output, indent=2, allow_nan=False))
