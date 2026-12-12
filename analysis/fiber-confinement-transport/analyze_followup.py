"""Evaluate the registered follow-up runs F1-F3 (FOLLOWUP.md).

Reuses the input rule and statistics of analyze_transport.py unchanged. F1 is
the frictionless control at 4x contact stiffness, judged against R2; F2 and F3
are descriptive gap runs. Standard library only.

    python -B analyze_followup.py prepare DIR   # write the registered inputs
    python -B analyze_followup.py               # evaluate runs-followup/ into results/
"""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path
from statistics import fmean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze_transport as at  # noqa: E402

ROOT = at.ROOT
FOLLOWUP = {
    "F1": {"gap_mm": 1.80, "stiffness": 4, "steps": 131072, "cycles": 20, "friction": 0.0,
           "role": "frictionless control at 4x stiffness, baseline R2"},
    "F2": {"gap_mm": 1.825, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "gap, descriptive"},
    "F3": {"gap_mm": 1.775, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "gap, descriptive"},
}
FRICTION_BASELINE = "R2"


def case_name(plan):
    gap = f"{plan['gap_mm']:.3f}".replace(".", "p")
    name = f"edge-g{gap}-n{plan['steps']}-m101-k{plan['stiffness']}-p{plan['cycles']}"
    return name + ("-mu0" if plan["friction"] == 0 else "")


def load_followup(folder, label, reference, mode, overlay):
    plan = FOLLOWUP[label]
    missing = [name for name in at.NEW_FILES if not (folder / name).is_file()]
    if missing:
        raise ValueError(f"{label}: missing {', '.join(missing)}")
    problems = at.config_problems(at.read_json(folder / "common.json"), reference, plan)
    if problems:
        raise ValueError(f"{label}: input differs from the registered run: {problems}")
    if at.read_json(folder / "mode.json") != mode:
        raise ValueError(f"{label}: mode.json differs from the archived 2.18 us run")
    manifest = at.read_json(folder / "run.json")
    if manifest.get("case") != case_name(plan):
        raise ValueError(f"{label}: case should be {case_name(plan)}")
    if manifest.get("solver_sha256") != at.SOLVER_SHA256:
        raise ValueError(f"{label}: solver differs from the archived runs")
    if manifest.get("mode_solver_overlay") != overlay:
        raise ValueError(f"{label}: solver overlay differs from the archived 2.18 us run")
    status = manifest.get("status")
    if status not in at.STATUSES:
        raise ValueError(f"{label}: status must be one of {at.STATUSES}")
    values = at.native_cycles(folder / "p0_cycles.csv")
    if manifest.get("cycles_completed") != len(values) or len(values) > plan["cycles"]:
        raise ValueError(f"{label}: cycles_completed does not match p0_cycles.csv")
    if status == "complete" and len(values) != plan["cycles"]:
        raise ValueError(f"{label}: a complete run must contain {plan['cycles']} cycles")
    if not values:
        return at.make_run(label, plan, manifest["case"], status, values, [], [0.0])
    loads, overlaps = at.contact_columns(at.read_rows(folder / "cycles.csv"), values, label)
    return at.make_run(label, plan, manifest["case"], status, values, loads, overlaps)


def evaluate(runs, baseline):
    report = {"runs": {}, "missing": [label for label in FOLLOWUP if label not in runs]}
    for label, run in runs.items():
        report["runs"][label] = {
            "case": run["case"], "gap_mm": run["plan"]["gap_mm"], "status": run["status"],
            "accepted": run["accepted"], "cycles": len(run["values"]),
            "max_overlap_um": max(run["overlaps"]),
            "mean_load_duty_percent": fmean(run["loads"]) if run["loads"] else None,
            "loaded_from_cycle_5": any(load > 0 for load in run["loads"][4:]),
            "window": at.window(run["values"]) if len(run["values"]) >= at.MIN_CYCLES else None}
    friction = runs.get("F1")
    if friction and friction["accepted"]:
        stats = at.window(friction["values"])
        reference = fmean(baseline["values"][:len(friction["values"])])
        band = at.FRICTION_SHARE * abs(reference)
        if -band < stats["low_um"] and stats["high_um"] < band:
            verdict = "friction-driven"
        elif stats["low_um"] <= reference <= stats["high_um"]:
            verdict = "friction-independent"
        else:
            verdict = "undetermined"
        report["friction"] = {"verdict": verdict, "baseline": FRICTION_BASELINE,
                              "reference_um": reference, "band_um": band}
    else:
        verdict = "not accepted" if friction else "not run"
        report["friction"] = {"verdict": verdict, "baseline": FRICTION_BASELINE,
                              "reference_um": None, "band_um": None}
    return report


def load_all(runs_dir):
    receipts, reference, _ = at.load_archived()
    mode = at.read_json(at.ARCHIVE / "inputs/2p18/mode.json")
    overlay = receipts["2p18"]["mode_solver_overlay"]
    base_dir = ROOT / "runs" / FRICTION_BASELINE
    baseline = at.load_new(base_dir, FRICTION_BASELINE, reference, mode, overlay)
    runs = {}
    if runs_dir.is_dir():
        for folder in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            if folder.name not in FOLLOWUP:
                raise ValueError(f"{folder.name} is not a registered follow-up run")
            runs[folder.name] = load_followup(folder, folder.name, reference, mode, overlay)
    return runs, baseline


def write_outputs(runs, report, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = ["run", "case", "gap_mm", "stiffness_multiple", "friction", "status", "accepted",
              "cycles", "mean_um", "ci95_half_um", "low_um", "high_um", "lag1",
              "mean_load_duty_percent", "loaded_from_cycle_5", "max_overlap_um"]
    with (out_dir / "followup-summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for label, run in runs.items():
            item, stats = report["runs"][label], report["runs"][label]["window"] or {}
            writer.writerow({
                "run": label, "case": run["case"], "gap_mm": run["plan"]["gap_mm"],
                "stiffness_multiple": run["plan"]["stiffness"], "friction": run["plan"]["friction"],
                "status": run["status"], "accepted": run["accepted"], "cycles": len(run["values"]),
                "mean_um": stats.get("mean_um"), "ci95_half_um": stats.get("ci95_half_um"),
                "low_um": stats.get("low_um"), "high_um": stats.get("high_um"),
                "lag1": stats.get("lag1"), "mean_load_duty_percent": item["mean_load_duty_percent"],
                "loaded_from_cycle_5": item["loaded_from_cycle_5"],
                "max_overlap_um": item["max_overlap_um"]})
    text = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False, default=str)
    (out_dir / "followup.json").write_text(text + "\n", encoding="utf-8")


def prepare(target):
    _, reference, _ = at.load_archived()
    receipts = at.read_json(at.ARCHIVE / "inputs/provenance.json")
    for label, plan in FOLLOWUP.items():
        folder = target / label
        folder.mkdir(parents=True, exist_ok=False)
        common = at.build_common(reference, plan)
        assert not at.config_problems(common, reference, plan)
        (folder / "common.json").write_text(json.dumps(common, indent=2) + "\n", encoding="utf-8")
        shutil.copyfile(at.ARCHIVE / "inputs/2p18/mode.json", folder / "mode.json")
        manifest = {"case": case_name(plan), "solver_sha256": at.SOLVER_SHA256,
                    "mode_solver_overlay": receipts["2p18"]["mode_solver_overlay"], **plan}
        (folder / "plan.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{label}  {case_name(plan)}  -> {folder}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", default="evaluate", choices=("evaluate", "prepare"))
    parser.add_argument("target", nargs="?", type=Path)
    parser.add_argument("--runs", type=Path, default=ROOT / "runs-followup")
    parser.add_argument("--out", type=Path, default=ROOT / "results")
    args = parser.parse_args(argv)
    if args.command == "prepare":
        if args.target is None:
            parser.error("prepare needs a target directory")
        prepare(args.target)
        return 0
    runs, baseline = load_all(args.runs)
    report = evaluate(runs, baseline)
    write_outputs(runs, report, args.out)
    for label, item in report["runs"].items():
        w = item["window"]
        interval = f"{w['mean_um']:9.1f} +/- {w['ci95_half_um']:6.1f}" if w else "  (fewer than 10 cycles)"
        print(f"{label} {item['gap_mm']:.3f} {item['status']:9} {item['cycles']:3d} {interval} "
              f"load {item['mean_load_duty_percent'] or 0:5.2f}% overlap {item['max_overlap_um']:.3f}"
              f"{'' if item['accepted'] else '  not accepted'}")
    if report["missing"]:
        print("not yet available:", ", ".join(report["missing"]))
    print(f"friction check vs {FRICTION_BASELINE}: {report['friction']['verdict']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
