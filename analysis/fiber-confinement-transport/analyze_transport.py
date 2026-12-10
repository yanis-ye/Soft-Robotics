"""Evaluate the preregistered confinement-transport criteria (PREREGISTRATION.md).

The archived 1.80 mm runs come from ../fiber-edge-time-step. Each new run lives
in runs/<ID>/. Every new input must differ from the archived 2.18 us input only
in the registered fields. The script then evaluates C1-C4 and the friction
check exactly as registered and writes results/summary.csv and
results/criteria.json. Standard library only.

    python -B analyze_transport.py prepare DIR   # write the registered inputs
    python -B analyze_transport.py               # evaluate runs/ into results/
"""
import argparse
import copy
import csv
import hashlib
import json
import math
import shutil
import sys
from pathlib import Path
from statistics import fmean, stdev


ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT.parent / "fiber-edge-time-step"

FREQUENCY_HZ = 3.5
MID_RADIUS_M = 0.0065
UNIT_STIFFNESS_N_M2 = 3519069.2307692315  # 1x normal line stiffness; archived runs use 2x
SOLVER_SHA256 = "ac967852fc0c53dadda1facf0a78ddce355a6aacb11d71b26f02fb4975abf10a"

# gap (mm), stiffness multiple, steps per drive cycle, planned cycles, friction coefficient
PLAN = {
    "R1": {"gap_mm": 1.90, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "wider-gap control"},
    "R2": {"gap_mm": 1.80, "stiffness": 4, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "contact stiffness"},
    "R3": {"gap_mm": 1.80, "stiffness": 2, "steps": 524288, "cycles": 20, "friction": 0.35,
           "role": "third time step"},
    "R4": {"gap_mm": 1.80, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.0,
           "role": "frictionless walls"},
    "R5": {"gap_mm": 1.85, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "gap, descriptive"},
    "R6": {"gap_mm": 1.75, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
           "role": "gap, descriptive"},
}
ARCHIVED = {
    "2p18": {"gap_mm": 1.80, "stiffness": 2, "steps": 131072, "cycles": 20, "friction": 0.35,
             "role": "archived"},
    "1p09": {"gap_mm": 1.80, "stiffness": 2, "steps": 262144, "cycles": 20, "friction": 0.35,
             "role": "archived"},
}
NARROW = ("2p18", "1p09", "R2", "R3")  # 1.80 mm runs with wall friction, used by C1 and C2
REQUIRED_NARROW = "R2"  # C1 and C2 need the stiffness check; C3 needs R1
MIN_CYCLES = 10
OVERLAP_LIMIT_UM = 5.0
CONTROL_FROM_CYCLE = 5
CONTROL_LIMIT_UM = 10.0
RATIO_LIMIT = 2.0
FRICTION_SHARE = 0.25
STATUSES = ("complete", "running", "hard_stop")
NEW_FILES = ("common.json", "mode.json", "p0_cycles.csv", "cycles.csv", "run.json")
# Two-sided 95% Student-t quantiles t(0.975, df), checked against SciPy.
T975 = {
    3: 3.1824463052837078, 4: 2.7764451051977934, 5: 2.5705818356363146,
    6: 2.4469118511449786, 7: 2.364624251592784, 8: 2.306004135204166,
    9: 2.262157162798205, 10: 2.228138851986274, 11: 2.200985160091639,
    12: 2.1788128296672284, 13: 2.1603686564627913, 14: 2.144786687917804,
    15: 2.131449545559776, 16: 2.1199052992212546, 17: 2.1098155778333156,
    18: 2.1009220402410382, 19: 2.0930240544083087,
}


def case_name(plan):
    gap = f"{plan['gap_mm']:.2f}".replace(".", "p")
    name = f"edge-g{gap}-n{plan['steps']}-m101-k{plan['stiffness']}-p{plan['cycles']}"
    return name + ("-mu0" if plan["friction"] == 0 else "")


def registered_fields(plan):
    gap = plan["gap_mm"] * 1e-3
    return {
        "conditions.gap_m": [gap],
        "shared.channel.inner_radius_m": MID_RADIUS_M - gap / 2,
        "shared.contact.normal_stiffness_n_m2": plan["stiffness"] * UNIT_STIFFNESS_N_M2,
        "shared.contact.friction_coefficient": plan["friction"],
        "shared.numerics.time_step_s": 1.0 / (FREQUENCY_HZ * plan["steps"]),
        # One extra step lets the native cycle writer close the last cycle.
        "shared.numerics.total_time_s": (plan["cycles"] + 1 / plan["steps"]) / FREQUENCY_HZ,
    }


def flatten(node, prefix=""):
    if not isinstance(node, dict):
        return {prefix[:-1]: node}
    flat = {}
    for key, value in node.items():
        flat.update(flatten(value, f"{prefix}{key}."))
    return flat


def same(actual, expected):
    if isinstance(expected, list):
        return (isinstance(actual, list) and len(actual) == len(expected)
                and all(same(a, e) for a, e in zip(actual, expected)))
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                and math.isclose(actual, expected, rel_tol=1e-12, abs_tol=0.0))
    return actual == expected


def config_problems(common, reference, plan):
    actual, base, registered = flatten(common), flatten(reference), registered_fields(plan)
    problems = []
    for key in sorted(set(actual) | set(base) | set(registered)):
        if key in registered:
            if key not in actual or not same(actual[key], registered[key]):
                problems.append(f"{key} = {actual.get(key)!r}, registered {registered[key]!r}")
        elif key not in actual or key not in base or actual[key] != base[key]:
            problems.append(f"{key} differs from the archived 2.18 us input")
    return problems


def build_common(reference, plan):
    common = copy.deepcopy(reference)
    for key, value in registered_fields(plan).items():
        node = common
        *parts, last = key.split(".")
        for part in parts:
            node = node[part]
        node[last] = value
    return common


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def native_cycles(path):
    rows = read_rows(path)
    if [int(row["period_index"]) for row in rows] != list(range(len(rows))):
        raise ValueError(f"{path}: period_index must run 0, 1, 2, ...")
    return [1e6 * float(row["relative_displacement_m"]) for row in rows]


def contact_columns(rows, values, where):
    if [int(row["cycle"]) for row in rows] != list(range(1, len(values) + 1)):
        raise ValueError(f"{where}: audit cycles must match the native cycles")
    for row, value in zip(rows, values):
        if row.get("dx_um") not in (None, "") and abs(float(row["dx_um"]) - value) > 1e-6:
            raise ValueError(f"{where}: audit dx_um differs from the native cycle {row['cycle']}")
    return ([float(row["load_duty_percent"]) for row in rows],
            [float(row["max_penetration_um"]) for row in rows])


def make_run(label, plan, case, status, values, loads, overlaps):
    accepted = (status != "hard_stop" and len(values) >= MIN_CYCLES
                and max(overlaps) <= OVERLAP_LIMIT_UM)
    return {"label": label, "plan": plan, "case": case, "status": status, "values": values,
            "loads": loads, "overlaps": overlaps, "accepted": accepted}


def load_archived():
    receipts = read_json(ARCHIVE / "inputs/provenance.json")
    reference = read_json(ARCHIVE / "inputs/2p18/common.json")
    audit = read_rows(ARCHIVE / "audit/cycles.csv")
    runs = {}
    for label, plan in ARCHIVED.items():
        folder, record = ARCHIVE / "inputs" / label, receipts[label]
        expected = {"p0_cycles.csv": record["cycles"]["sha256"],
                    "common.json": record["common_sha256"], "mode.json": record["mode_sha256"]}
        for name, digest in expected.items():
            if sha256(folder / name) != digest:
                raise ValueError(f"SHA-256 mismatch in archived {label}/{name}")
        if record["case"] != case_name(plan) or record["solver_sha256"] != SOLVER_SHA256:
            raise ValueError(f"Archived {label} is not the registered baseline")
        problems = config_problems(read_json(folder / "common.json"), reference, plan)
        if problems:
            raise ValueError(f"Registered rule does not reproduce archived {label}: {problems}")
        values = native_cycles(folder / "p0_cycles.csv")
        rows = [row for row in audit if row["case"] == record["case"]]
        loads, overlaps = contact_columns(rows, values, f"archived {label}")
        runs[label] = make_run(label, plan, record["case"], "complete", values, loads, overlaps)
    return receipts, reference, runs


def load_new(folder, label, reference, mode, overlay):
    plan = PLAN[label]
    missing = [name for name in NEW_FILES if not (folder / name).is_file()]
    if missing:
        raise ValueError(f"{label}: missing {', '.join(missing)}")
    problems = config_problems(read_json(folder / "common.json"), reference, plan)
    if problems:
        raise ValueError(f"{label}: input differs from the registered run: {problems}")
    if read_json(folder / "mode.json") != mode:
        raise ValueError(f"{label}: mode.json differs from the archived 2.18 us run")
    manifest = read_json(folder / "run.json")
    if manifest.get("case") != case_name(plan):
        raise ValueError(f"{label}: case should be {case_name(plan)}")
    if manifest.get("solver_sha256") != SOLVER_SHA256:
        raise ValueError(f"{label}: solver differs from the archived runs")
    if manifest.get("mode_solver_overlay") != overlay:
        raise ValueError(f"{label}: solver overlay differs from the archived 2.18 us run")
    status = manifest.get("status")
    if status not in STATUSES:
        raise ValueError(f"{label}: status must be one of {STATUSES}")
    values = native_cycles(folder / "p0_cycles.csv")
    if manifest.get("cycles_completed") != len(values) or len(values) > plan["cycles"]:
        raise ValueError(f"{label}: cycles_completed does not match p0_cycles.csv")
    if status == "complete" and len(values) != plan["cycles"]:
        raise ValueError(f"{label}: a complete run must contain {plan['cycles']} cycles")
    if not values:
        return make_run(label, plan, manifest["case"], status, values, [], [0.0])
    loads, overlaps = contact_columns(read_rows(folder / "cycles.csv"), values, label)
    return make_run(label, plan, manifest["case"], status, values, loads, overlaps)


def window(values):
    count = len(values)
    mean, spread = fmean(values), stdev(values)
    half = T975[count - 1] * spread / math.sqrt(count)
    deviations = [value - mean for value in values]
    scale = sum(d * d for d in deviations)
    lag1 = sum(a * b for a, b in zip(deviations, deviations[1:])) / scale if scale else None
    return {"cycles": count, "mean_um": mean, "sd_um": spread, "ci95_half_um": half,
            "low_um": mean - half, "high_um": mean + half, "lag1": lag1}


def evaluate(runs):
    report = {"runs": {}, "missing": [label for label in PLAN if label not in runs]}
    for label, run in runs.items():
        report["runs"][label] = {
            "case": run["case"], "status": run["status"], "accepted": run["accepted"],
            "max_overlap_um": max(run["overlaps"]),
            "window": window(run["values"]) if len(run["values"]) >= MIN_CYCLES else None}

    # C4: native acceptance. Only accepted runs enter C1-C3.
    report["C4"] = {label: run["accepted"] for label, run in runs.items() if label in PLAN}
    narrow = [label for label in NARROW if label in runs and runs[label]["accepted"]]
    ready = REQUIRED_NARROW in narrow

    # C1: every accepted 1.80 mm run moves in -x, its 95% interval excluding zero.
    c1 = {label: report["runs"][label]["window"]["high_um"] < 0 for label in narrow}
    report["C1"] = {"pass": ready and all(c1.values()), "runs": c1}

    # C2: on the common window, the largest mean magnitude is at most twice the smallest.
    common = min(len(runs[label]["values"]) for label in narrow)
    magnitudes = {label: -fmean(runs[label]["values"][:common]) for label in narrow}
    smallest, largest = min(magnitudes.values()), max(magnitudes.values())
    report["C2"] = {"pass": ready and smallest > 0 and largest <= RATIO_LIMIT * smallest,
                    "common_cycles": common, "mean_magnitude_um": magnitudes,
                    "ratio": largest / smallest if smallest > 0 else None}

    # C3: the 1.90 mm control stays off the wall from cycle 5 and barely drifts.
    control = runs.get("R1")
    if control and control["accepted"]:
        tail = control["values"][CONTROL_FROM_CYCLE - 1:]
        tail_loads = control["loads"][CONTROL_FROM_CYCLE - 1:]
        report["C3"] = {"pass": all(load == 0 for load in tail_loads)
                        and abs(fmean(tail)) < CONTROL_LIMIT_UM,
                        "cycles": [CONTROL_FROM_CYCLE, len(control["values"])],
                        "mean_um": fmean(tail), "max_load_duty_percent": max(tail_loads)}
    else:
        report["C3"] = {"pass": False, "cycles": None, "mean_um": None,
                        "max_load_duty_percent": None}

    if not report["C1"]["pass"]:
        level = "none"
    elif report["C2"]["pass"]:
        level = "magnitude+control" if report["C3"]["pass"] else "magnitude"
    else:
        level = "direction+control" if report["C3"]["pass"] else "direction"
    steps = sorted({runs[label]["plan"]["steps"] for label in narrow})
    report["conclusion"] = {"level": level, "time_steps": len(steps),
                            "stiffness_multiples": sorted({runs[l]["plan"]["stiffness"]
                                                           for l in narrow})}

    # Descriptive friction check against the archived 2.18 us run on the same cycles.
    friction = runs.get("R4")
    if friction and friction["accepted"]:
        stats = window(friction["values"])
        reference = fmean(runs["2p18"]["values"][:len(friction["values"])])
        band = FRICTION_SHARE * abs(reference)
        if -band < stats["low_um"] and stats["high_um"] < band:
            verdict = "friction-driven"
        elif stats["low_um"] <= reference <= stats["high_um"]:
            verdict = "friction-independent"
        else:
            verdict = "undetermined"
        report["friction"] = {"verdict": verdict, "reference_um": reference, "band_um": band}
    else:
        verdict = "not accepted" if friction else "not run"
        report["friction"] = {"verdict": verdict, "reference_um": None, "band_um": None}
    return report


def load_all(runs_dir):
    receipts, reference, runs = load_archived()
    mode = read_json(ARCHIVE / "inputs/2p18/mode.json")
    overlay = receipts["2p18"]["mode_solver_overlay"]
    if runs_dir.is_dir():
        for folder in sorted(path for path in runs_dir.iterdir() if path.is_dir()):
            if folder.name not in PLAN:
                raise ValueError(f"{folder.name} is not a registered run")
            runs[folder.name] = load_new(folder, folder.name, reference, mode, overlay)
    return runs


def write_outputs(runs, report, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = ["run", "case", "gap_mm", "stiffness_multiple", "time_step_us", "friction",
              "status", "accepted", "cycles", "mean_um", "sd_um", "ci95_half_um", "low_um",
              "high_um", "lag1", "mean_load_duty_percent", "max_overlap_um"]
    with (out_dir / "summary.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for label, run in runs.items():
            plan, stats = run["plan"], report["runs"][label]["window"] or {}
            writer.writerow({
                "run": label, "case": run["case"], "gap_mm": plan["gap_mm"],
                "stiffness_multiple": plan["stiffness"],
                "time_step_us": 1e6 / (FREQUENCY_HZ * plan["steps"]),
                "friction": plan["friction"], "status": run["status"],
                "accepted": run["accepted"], "cycles": len(run["values"]),
                "mean_um": stats.get("mean_um"), "sd_um": stats.get("sd_um"),
                "ci95_half_um": stats.get("ci95_half_um"), "low_um": stats.get("low_um"),
                "high_um": stats.get("high_um"), "lag1": stats.get("lag1"),
                "mean_load_duty_percent": fmean(run["loads"]) if run["loads"] else None,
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
              f"{1e6 / (FREQUENCY_HZ * plan['steps']):5.3f}  {plan['friction']:.2f}  "
              f"{run['status']:9} {len(run['values']):3d}   {interval}      "
              f"{max(run['overlaps']):.3f}{'' if run['accepted'] else '  not accepted'}")
    if report["missing"]:
        print("not yet available:", ", ".join(report["missing"]))
    c2 = report["C2"]
    ratio = "n/a" if c2["ratio"] is None else f"{c2['ratio']:.2f}"
    print(f"C1 direction {report['C1']['pass']}; C2 magnitude {c2['pass']} "
          f"(ratio {ratio} on cycles 1-{c2['common_cycles']}); C3 control {report['C3']['pass']}")
    print(f"Conclusion level: {report['conclusion']['level']} "
          f"({report['conclusion']['time_steps']} time steps); "
          f"friction check: {report['friction']['verdict']}")


def prepare(target):
    _, reference, _ = load_archived()
    receipts = read_json(ARCHIVE / "inputs/provenance.json")
    for label, plan in PLAN.items():
        folder = target / label
        folder.mkdir(parents=True, exist_ok=False)
        common = build_common(reference, plan)
        assert not config_problems(common, reference, plan)
        (folder / "common.json").write_text(json.dumps(common, indent=2) + "\n", encoding="utf-8")
        shutil.copyfile(ARCHIVE / "inputs/2p18/mode.json", folder / "mode.json")
        manifest = {"case": case_name(plan), "solver_sha256": SOLVER_SHA256,
                    "mode_solver_overlay": receipts["2p18"]["mode_solver_overlay"]}
        manifest.update(plan)
        (folder / "plan.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"{label}  {case_name(plan)}  -> {folder}")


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
    runs = load_all(args.runs)
    report = evaluate(runs)
    write_outputs(runs, report, args.out)
    print_report(runs, report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
