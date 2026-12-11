"""Evaluate the preregistered follow-up runs R7-R10 (PREREGISTRATION.md here).

The follow-up reuses the first round in ../fiber-confinement-transport: the same
solver, the same archived 2.18 us baseline, the same registered input fields and
the same acceptance rule (C4). R7 and R8 test whether the negative transport at a
1.80 mm full gap needs wall friction (criterion M). R9 and R10 test whether the
positive transport seen at 1.75 mm in the first-round run R6 survives a second
time step and a second contact stiffness (criteria G1 and G2). Standard library
only.

    python -B analyze_followup.py prepare DIR   # write the registered inputs
    python -B analyze_followup.py               # evaluate runs/ into results/
"""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
FIRST = ROOT.parent / "fiber-confinement-transport"
sys.path.insert(0, str(FIRST))
import analyze_transport as base  # noqa: E402  first-round rules and loaders

# gap (mm), stiffness multiple, steps per drive cycle, planned cycles, friction coefficient
PLAN = {
    "R7": {"gap_mm": 1.80, "stiffness": 4, "steps": 131072, "cycles": 20, "friction": 0.0,
           "role": "frictionless walls, 4x stiffness"},
    "R8": {"gap_mm": 1.80, "stiffness": 8, "steps": 131072, "cycles": 20, "friction": 0.0,
           "role": "frictionless walls, 8x stiffness"},
    "R9": {"gap_mm": 1.75, "stiffness": 2, "steps": 262144, "cycles": 20, "friction": 0.35,
           "role": "1.75 mm, second time step"},
    "R10": {"gap_mm": 1.75, "stiffness": 4, "steps": 131072, "cycles": 20, "friction": 0.35,
            "role": "1.75 mm, second contact stiffness"},
}
FRICTIONLESS = ("R7", "R8")
REQUIRED_FRICTIONLESS = "R7"
GAP_175 = ("R6", "R9", "R10")  # R6 comes from the first round
REQUIRED_175 = "R9"
STRONG_SHARE = 0.25
HALF_SHARE = 0.5
RATIO_LIMIT = 2.0


def load_run(folder, label, reference, mode, overlay):
    """The first round's load_new, with this round's plan."""
    plan = PLAN[label]
    missing = [name for name in base.NEW_FILES if not (folder / name).is_file()]
    if missing:
        raise ValueError(f"{label}: missing {', '.join(missing)}")
    problems = base.config_problems(base.read_json(folder / "common.json"), reference, plan)
    if problems:
        raise ValueError(f"{label}: input differs from the registered run: {problems}")
    if base.read_json(folder / "mode.json") != mode:
        raise ValueError(f"{label}: mode.json differs from the archived 2.18 us run")
    manifest = base.read_json(folder / "run.json")
    if manifest.get("case") != base.case_name(plan):
        raise ValueError(f"{label}: case should be {base.case_name(plan)}")
    if manifest.get("solver_sha256") != base.SOLVER_SHA256:
        raise ValueError(f"{label}: solver differs from the archived runs")
    if manifest.get("mode_solver_overlay") != overlay:
        raise ValueError(f"{label}: solver overlay differs from the archived 2.18 us run")
    status = manifest.get("status")
    if status not in base.STATUSES:
        raise ValueError(f"{label}: status must be one of {base.STATUSES}")
    values = base.native_cycles(folder / "p0_cycles.csv")
    if manifest.get("cycles_completed") != len(values) or len(values) > plan["cycles"]:
        raise ValueError(f"{label}: cycles_completed does not match p0_cycles.csv")
    if status == "complete" and len(values) != plan["cycles"]:
        raise ValueError(f"{label}: a complete run must contain {plan['cycles']} cycles")
    if not values:
        return base.make_run(label, plan, manifest["case"], status, values, [], [0.0])
    loads, overlaps = base.contact_columns(base.read_rows(folder / "cycles.csv"), values, label)
    return base.make_run(label, plan, manifest["case"], status, values, loads, overlaps)


def load_first():
    return base.load_all(FIRST / "runs")


def load_followup(runs_dir):
    receipts = base.read_json(base.ARCHIVE / "inputs/provenance.json")
    reference = base.read_json(base.ARCHIVE / "inputs/2p18/common.json")
    mode = base.read_json(base.ARCHIVE / "inputs/2p18/mode.json")
    overlay = receipts["2p18"]["mode_solver_overlay"]
    runs = {}
    if runs_dir.is_dir():
        for folder in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            if folder.name not in PLAN:
                raise ValueError(f"{folder.name} is not a registered follow-up run")
            runs[folder.name] = load_run(folder, folder.name, reference, mode, overlay)
    return runs


def reference_magnitude(first):
    """Smallest first-round 1.80 mm mean magnitude with wall friction (C2 window)."""
    magnitudes = base.evaluate(first)["C2"]["mean_magnitude_um"]
    return min(magnitudes.values()), magnitudes


def friction_check(runs, m_ref):
    """Criterion M: does the 1.80 mm negative transport need wall friction?"""
    state = {}
    for label in FRICTIONLESS:
        run = runs.get(label)
        if run is None:
            state[label] = "not run"
        elif not run["accepted"]:
            state[label] = "not accepted"
        elif not all(load > 0 for load in run["loads"]):
            state[label] = "left the wall"
        else:
            state[label] = "qualifies"
    qualifying = [label for label in FRICTIONLESS if state[label] == "qualifies"]
    stats = {label: base.window(runs[label]["values"]) for label in qualifying}
    strong, half = -STRONG_SHARE * m_ref, -HALF_SHARE * m_ref
    if REQUIRED_FRICTIONLESS not in qualifying:
        verdict = "undetermined"
    elif all(stats[label]["low_um"] > strong for label in qualifying):
        verdict = "friction-required"
    elif all(stats[label]["low_um"] > half for label in qualifying):
        verdict = "friction-halves"
    elif all(stats[label]["high_um"] < half for label in qualifying):
        verdict = "friction-independent"
    else:
        verdict = "undetermined"
    return {"verdict": verdict, "reference_um": m_ref, "strong_bound_um": strong,
            "half_bound_um": half, "runs": state, "qualifying": qualifying}


def gap_check(first, runs):
    """Criteria G1 and G2: is the positive transport at 1.75 mm robust?"""
    pool = {"R6": first.get("R6")}
    pool.update({label: runs.get(label) for label in ("R9", "R10")})
    members = [label for label in GAP_175 if pool[label] is not None and pool[label]["accepted"]]
    ready = REQUIRED_175 in members and "R6" in members
    g1_runs = {label: base.window(pool[label]["values"])["low_um"] > 0 for label in members}
    g1 = ready and all(g1_runs.values())
    if members:
        common = min(len(pool[label]["values"]) for label in members)
        means = {label: fmean(pool[label]["values"][:common]) for label in members}
        smallest, largest = min(means.values()), max(means.values())
        ratio = largest / smallest if smallest > 0 else None
    else:
        common, means, smallest, largest, ratio = None, {}, None, None, None
    g2 = g1 and smallest > 0 and largest <= RATIO_LIMIT * smallest
    level = "direction+magnitude" if g2 else ("direction" if g1 else "none")
    steps = sorted({pool[label]["plan"]["steps"] for label in members})
    stiffness = sorted({pool[label]["plan"]["stiffness"] for label in members})
    return {"G1": {"pass": g1, "runs": g1_runs}, "G2": {"pass": g2, "common_cycles": common,
            "mean_um": means, "ratio": ratio}, "level": level, "members": members,
            "time_steps": len(steps), "stiffness_multiples": stiffness}


def evaluate(first, runs):
    m_ref, magnitudes = reference_magnitude(first)
    report = {"runs": {}, "missing": [label for label in PLAN if label not in runs],
              "first_round_magnitudes_um": magnitudes}
    for label, run in runs.items():
        report["runs"][label] = {
            "case": run["case"], "status": run["status"], "accepted": run["accepted"],
            "max_overlap_um": max(run["overlaps"]),
            "min_load_duty_percent": min(run["loads"]) if run["loads"] else None,
            "window": (base.window(run["values"]) if len(run["values"]) >= base.MIN_CYCLES
                       else None)}
    report["C4"] = {label: run["accepted"] for label, run in runs.items()}
    report["M"] = friction_check(runs, m_ref)
    report["G"] = gap_check(first, runs)
    return report


def write_outputs(runs, report, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = ["run", "case", "gap_mm", "stiffness_multiple", "time_step_us", "friction",
              "status", "accepted", "cycles", "mean_um", "sd_um", "ci95_half_um", "low_um",
              "high_um", "lag1", "mean_load_duty_percent", "min_load_duty_percent",
              "max_overlap_um"]
    with (out_dir / "summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for label, run in runs.items():
            plan, stats = run["plan"], report["runs"][label]["window"] or {}
            writer.writerow({
                "run": label, "case": run["case"], "gap_mm": plan["gap_mm"],
                "stiffness_multiple": plan["stiffness"],
                "time_step_us": 1e6 / (base.FREQUENCY_HZ * plan["steps"]),
                "friction": plan["friction"], "status": run["status"],
                "accepted": run["accepted"], "cycles": len(run["values"]),
                "mean_um": stats.get("mean_um"), "sd_um": stats.get("sd_um"),
                "ci95_half_um": stats.get("ci95_half_um"), "low_um": stats.get("low_um"),
                "high_um": stats.get("high_um"), "lag1": stats.get("lag1"),
                "mean_load_duty_percent": fmean(run["loads"]) if run["loads"] else None,
                "min_load_duty_percent": min(run["loads"]) if run["loads"] else None,
                "max_overlap_um": max(run["overlaps"])})
    text = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False, default=str)
    (out_dir / "criteria.json").write_text(text + "\n", encoding="utf-8")


def print_report(runs, report):
    print("run   gap   k  dt(us)  mu    status    cycles  mean +/- 95% (um/cycle)  overlap")
    for label, run in runs.items():
        plan, stats = run["plan"], report["runs"][label]["window"]
        interval = (f"{stats['mean_um']:9.1f} +/- {stats['ci95_half_um']:6.1f}"
                    if stats else "        (fewer than 10 cycles)")
        print(f"{label:5} {plan['gap_mm']:.2f}  {plan['stiffness']}  "
              f"{1e6 / (base.FREQUENCY_HZ * plan['steps']):5.3f}  {plan['friction']:.2f}  "
              f"{run['status']:9} {len(run['values']):3d}   {interval}      "
              f"{max(run['overlaps']):.3f}{'' if run['accepted'] else '  not accepted'}")
    if report["missing"]:
        print("not yet available:", ", ".join(report["missing"]))
    m, g = report["M"], report["G"]
    print(f"M friction: {m['verdict']} (reference {m['reference_um']:.1f} um/cycle; "
          f"runs {m['runs']})")
    ratio = "n/a" if g["G2"]["ratio"] is None else f"{g['G2']['ratio']:.2f}"
    print(f"G 1.75 mm: G1 {g['G1']['pass']}, G2 {g['G2']['pass']} (ratio {ratio}); "
          f"level {g['level']} with {g['members']}")


def prepare(target):
    _, reference, _ = base.load_archived()
    receipts = base.read_json(base.ARCHIVE / "inputs/provenance.json")
    for label, plan in PLAN.items():
        folder = target / label
        folder.mkdir(parents=True, exist_ok=False)
        common = base.build_common(reference, plan)
        assert not base.config_problems(common, reference, plan)
        (folder / "common.json").write_text(json.dumps(common, indent=2) + "\n", encoding="utf-8")
        shutil.copyfile(base.ARCHIVE / "inputs/2p18/mode.json", folder / "mode.json")
        manifest = {"case": base.case_name(plan), "solver_sha256": base.SOLVER_SHA256,
                    "mode_solver_overlay": receipts["2p18"]["mode_solver_overlay"]}
        manifest.update(plan)
        (folder / "plan.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{label}  {base.case_name(plan)}  -> {folder}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="evaluate", choices=("evaluate", "prepare"))
    parser.add_argument("target", nargs="?", type=Path, help="Fresh directory for prepare")
    parser.add_argument("--runs", type=Path, default=ROOT / "runs")
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args(argv)
    if args.command == "prepare":
        if args.target is None:
            parser.error("prepare needs a target directory")
        prepare(args.target)
        return 0
    first = load_first()
    runs = load_followup(args.runs)
    report = evaluate(first, runs)
    write_outputs(runs, report, args.out)
    print_report(runs, report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
