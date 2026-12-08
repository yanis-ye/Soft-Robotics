"""Run one matched, zero-flow Swing case through the MSF production validator."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

FREQUENCY = 3.5
MID_RADIUS_M = 0.0065


def settings(gap_mm, vertices, steps_per_cycle, cycles):
    gap = gap_mm * 1e-3
    if not 0.001 <= gap < 2 * MID_RADIUS_M:
        raise ValueError("Gap must fit the 1 mm fibre and leave a positive inner radius")
    if vertices < 3 or steps_per_cycle < 2 or cycles < 1:
        raise ValueError("Invalid spatial or temporal resolution")
    return {
        "conditions.gap_m": [gap],
        "shared.channel.inner_radius_m": MID_RADIUS_M - gap / 2,
        "shared.mesh.num_vertices": vertices,
        # One additional accepted step lets the native cycle writer cross the final boundary.
        "shared.numerics.total_time_s": (cycles + 1 / steps_per_cycle) / FREQUENCY,
        "shared.numerics.time_step_s": 1.0 / (FREQUENCY * steps_per_cycle),
    }


def run(args):
    root = args.msf.resolve()
    directory = args.output.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    original = root / "config/p0"
    common = json.loads((original / "common_bbhf_csf.json").read_text(encoding="utf-8"))
    updates = settings(args.gap_mm, args.vertices, args.steps_per_cycle, args.cycles)
    if args.activation_um is not None:
        if not (0 < args.activation_um <= 50):
            raise ValueError("Sensitivity check accepts a positive band up to the reference 50 microns")
        updates["shared.contact.activation_distance_m"] = args.activation_um * 1e-6
    for path, value in updates.items():
        node = common
        *parts, key = path.split(".")
        for part in parts:
            node = node[part]
        node[key] = value
    cfg_path = directory / "case.json"
    cfg_path.write_text(json.dumps(common, indent=2), encoding="utf-8")
    source_path = directory / "case.tsv"
    with (original / "parameter_sources.tsv").open(encoding="utf-8", newline="") as src:
        table = csv.DictReader(src, delimiter="\t")
        with source_path.open("w", encoding="utf-8", newline="") as dest:
            writer = csv.DictWriter(dest, fieldnames=table.fieldnames, delimiter="\t")
            writer.writeheader()
            for row in table:
                if row["parameter"] in updates:
                    row.update(value_si=json.dumps(updates[row["parameter"]]), source="Matched-gap protocol",
                               status="protocol", note="Prescribed geometry or discretization for this comparison.")
                writer.writerow(row)
    command = [sys.executable, str(root / "tools/p0/run_aligned.py"), "--mode", "swing",
               "--binary", str(args.binary.resolve()), "--run-dir", str(directory / "run"),
               "--gap-m", str(updates["conditions.gap_m"][0]), "--flow-peak-m-s", "0",
               "--common", str(cfg_path), "--parameter-sources", str(source_path)]
    if args.prepare_only:
        command.append("--prepare-only")
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--msf", type=Path, required=True, help="MSF P0 source checkout")
    parser.add_argument("--binary", type=Path, required=True, help="Instrumented Swing executable")
    parser.add_argument("--output", type=Path, required=True, help="Fresh case directory")
    parser.add_argument("--gap-mm", type=float, required=True)
    parser.add_argument("--vertices", type=int, default=51)
    parser.add_argument("--steps-per-cycle", type=int, default=2048)
    parser.add_argument("--cycles", type=int, default=4)
    parser.add_argument("--activation-um", type=float, help="Optional numerical activation-band sensitivity")
    parser.add_argument("--prepare-only", action="store_true")
    sys.exit(run(parser.parse_args()))
