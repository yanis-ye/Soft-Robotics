"""Compare per-step free-trajectory onset predictions with four cycles of held-out wall forces.

Usage: python audit_onset.py CASES_ROOT --output onset.csv
Directories follow run_case.py's <case>/run contract. Use only complete comparisons
at the same step size as their wide, 5 mm reference. The later free envelope is a
description of the WIDE trajectory; it cannot predict a constrained rod after contact.
"""
import argparse
import csv
import json
import math
from itertools import islice
from pathlib import Path

from geometry import diagnose, read_diagnostics, read_nodes, walls


def split_thresholds(frames, mid, radius, band, per_cycle):
    """Return (critical full gap in mm, limiting side) over [0,T], (T,4T]."""
    if len(frames) != 4 * per_cycle + 1:
        raise ValueError("four complete cycles are required")
    results = []
    for window in (frames[:per_cycle + 1], frames[per_cycle + 1:]):
        inner = mid - min(lo for _, lo, _ in window)
        outer = max(hi for _, _, hi in window) - mid
        largest = max(inner, outer)
        results.append((2000 * (radius + band + largest),
                        walls(inner >= largest - 1e-12, outer >= largest - 1e-12)))
    return results


def load_case(path):
    manifest = json.loads((path / "run_manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "complete":
        raise ValueError(f"incomplete run: {path}")
    shared = json.loads((path / "canonical_shared.json").read_text(encoding="utf-8"))["shared"]
    return shared, manifest["mode_config"]["frequency_hz"]


def verify_free_nodes(path, shared, n, mid, gap, radius):
    files = list(path.glob("datafiles/simDER_*.txt"))
    if len(files) != 1:
        raise ValueError(f"expected one raw node trajectory at {path}")
    frames = []
    with files[0].open() as node_stream, (path / "datafiles/diag.txt").open() as diag_stream:
        node_frames = read_nodes(node_stream, shared["mesh"]["num_vertices"], mid)
        diag_frames = read_diagnostics(diag_stream, mid, gap, radius)
        for (t, lo, hi), (td, ld, hd) in islice(zip(node_frames, diag_frames), n):
            if abs(t-td) > 1e-8 or max(abs(lo-ld), abs(hi-hd)) > 1e-10:
                raise ValueError(f"raw nodes and wall geometry disagree at {td} s")
            # Raw coordinates supply the independent geometry. Diagnostics retain
            # full-precision timestamps, while node records print ten digits.
            frames.append((td, lo, hi))
    if len(frames) != n:
        raise ValueError("incomplete raw node or diagnostic history")
    return frames


def first_load(path, count, dt):
    first_time, side = None, None
    with (path / "datafiles/diag.txt").open() as f:
        header = f.readline().lstrip("#").split()
        it, iin, iout = [header.index(c) for c in ("t", "innerNormalN", "outerNormalN")]
        rows = 0
        for idx, line in enumerate(islice(f, count)):
            fields = line.split()
            t, inner, outer = (float(fields[i]) for i in (it, iin, iout))
            if not math.isclose(t, idx * dt, abs_tol=1e-9) or not all(
                    math.isfinite(x) and x >= 0 for x in (inner, outer)):
                raise ValueError(f"invalid time or normal load at {path}, row {idx}")
            if first_time is None and (inner > 0 or outer > 0):
                first_time, side = t, walls(inner > 0, outer > 0)
            rows += 1
    if rows != count:
        raise ValueError(f"incomplete history: {path}")
    return first_time, side


def audit(root):
    for suffix in ("h", "f"):
        ref = root / f"g5000-{suffix}" / "run"
        shared, freq = load_case(ref)
        dt = shared["numerics"]["time_step_s"]
        per_cycle = round(1 / (dt * freq))
        if not math.isclose(per_cycle * dt * freq, 1, abs_tol=1e-11):
            raise ValueError("step must divide the drive period")
        n = 4 * per_cycle + 1
        ch = shared["channel"]
        mid = (ch["outer_radius_m"] + ch["inner_radius_m"]) / 2
        gap = ch["outer_radius_m"] - ch["inner_radius_m"]
        radius = shared["geometry"]["rod_radius_m"]
        band = shared["contact"]["activation_distance_m"]
        frames = verify_free_nodes(ref, shared, n, mid, gap, radius)
        first, later = split_thresholds(frames, mid, radius, band, per_cycle)
        for folder in sorted(root.glob(f"g[0-9][0-9][0-9][0-9]-{suffix}")):
            case = folder / "run"
            target, target_freq = load_case(case)
            ch2 = target["channel"]
            if (target_freq != freq or target["numerics"]["time_step_s"] != dt or
                    not math.isclose((ch2["inner_radius_m"] + ch2["outer_radius_m"])/2, mid)):
                raise ValueError(f"unmatched case: {case}")
            width = ch2["outer_radius_m"] - ch2["inner_radius_m"]
            pred = diagnose(frames, mid, radius, band, gap, [width], dt)["predictions"][0]
            t = pred["first_activation_time_s"]
            t_obs, observed = first_load(case, n, dt)
            yield dict(case=folder.name, steps_per_cycle=per_cycle, gap_mm=round(1000*width, 6),
                       free_cycle1_threshold_mm=round(first[0], 8), free_cycle1_wall=first[1],
                       free_cycles2_4_threshold_mm=round(later[0], 8), free_cycles2_4_wall=later[1],
                       predicted_ms=None if t is None else round(t*1000, 7),
                       predicted_wall=pred["first_activation_wall"],
                       observed_ms=None if t_obs is None else round(t_obs*1000, 7),
                       observed_wall=observed, observed_minus_predicted_steps=
                       None if t is None or t_obs is None else round((t_obs-t)/dt))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases_root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = list(audit(args.cases_root))
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
