"""Collect strictly accepted matches. Keep the cycle data and the solver's raw diagnostic evidence."""
import argparse
import csv
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from summarize import cycle_metrics, read_diag
import numpy as np


def collect(paths, output, archive):
    records = []
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=2) as evidence:
        for path in paths:
            run = path / "run"
            manifest = json.loads((run / "run_manifest.json").read_text(encoding="utf-8"))
            if manifest["status"] != "complete" or manifest["output_contract"] != "production":
                raise ValueError(f"{path}: no accepted production result")
            if manifest["mode"] != "swing" or manifest["selected_condition"]["flow_peak_velocity_m_s"] != 0:
                raise ValueError(f"{path}: expected zero-flow Swing")
            cfg = json.loads((run / "common.raw.json").read_text(encoding="utf-8"))["shared"]
            band = cfg["contact"]["activation_distance_m"]
            diag = read_diag(run / "datafiles/diag.txt", band)
            frequency = manifest["mode_config"]["frequency_hz"]
            cycles = cycle_metrics(diag, frequency, band)
            with (run / "datafiles/p0_cycles.csv").open(encoding="utf-8") as stream:
                official = list(csv.DictReader(stream))
            if len(cycles) != len(official):
                raise ValueError(f"{path}: cycle counts differ")
            for row, other in zip(cycles, official, strict=True):
                np.testing.assert_allclose(row["relative_displacement_m"],
                                           float(other["relative_displacement_m"]), atol=1e-12)
                records.append(dict(case=path.name, gap_mm=1000 * manifest["selected_condition"]["gap_m"],
                                    nodes=cfg["mesh"]["num_vertices"], activation_um=band*1e6,
                                    dt_s=cfg["numerics"]["time_step_s"], **row))
            for input_name in ("case.json", "case.tsv"):
                evidence.write(path / input_name, f"{path.name}/{input_name}")
            for filename in ("canonical_shared.json", "simulator.log", "run_manifest.json", "common.raw.json", "mode.raw.json", "common.option",
                             "parameter_sources.raw.tsv", "datafiles/p0_cycles.csv", "datafiles/diag.txt"):
                evidence.write(run / filename, f"{path.name}/run/{filename}")
            for trajectory in (run / "datafiles").glob("simDER_*.txt"):
                evidence.write(trajectory, f"{path.name}/run/datafiles/{trajectory.name}")
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, default=Path("cycles.csv"))
    parser.add_argument("--archive", type=Path, default=Path("diagnostics.zip"))
    args = parser.parse_args()
    collect(args.cases, args.output, args.archive)
