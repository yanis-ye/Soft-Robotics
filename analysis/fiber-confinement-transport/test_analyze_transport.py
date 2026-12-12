"""Synthetic checks of the registered decision rules. Run: python -B -m unittest"""
import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from statistics import fmean

import analyze_transport as at


ARCHIVED = {label: at.native_cycles(at.ARCHIVE / "inputs" / label / "p0_cycles.csv")
            for label in at.ARCHIVED}
CONTROL = [-31.4] + [1.29] * 19


class Runs:
    def __init__(self, root):
        self.root = root
        _, self.reference, _ = at.load_archived()
        receipts = at.read_json(at.ARCHIVE / "inputs/provenance.json")
        self.overlay = receipts["2p18"]["mode_solver_overlay"]

    def write(self, label, values, loads=None, overlaps=None, status="complete", edit=None):
        plan = at.PLAN[label]
        folder = self.root / label
        folder.mkdir(parents=True)
        common = at.build_common(self.reference, plan)
        if edit:
            edit(common)
        (folder / "common.json").write_text(json.dumps(common), encoding="utf-8")
        shutil.copyfile(at.ARCHIVE / "inputs/2p18/mode.json", folder / "mode.json")
        period = 1 / at.FREQUENCY_HZ
        with (folder / "p0_cycles.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["period_index", "t_begin_s", "t_end_s", "lab_displacement_m",
                             "flow_displacement_m", "relative_displacement_m", "Pi_rel"])
            for index, value in enumerate(values):
                writer.writerow([index, index * period, (index + 1) * period,
                                 value * 1e-6, 0, value * 1e-6, 0])
        loads = loads or [12.0] * len(values)
        overlaps = overlaps or [3.0] * len(values)
        with (folder / "cycles.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["cycle", "dx_um", "load_duty_percent", "max_penetration_um"])
            for cycle, row in enumerate(zip(values, loads, overlaps), start=1):
                writer.writerow([cycle, *row])
        manifest = {"case": at.case_name(plan), "solver_sha256": at.SOLVER_SHA256,
                    "mode_solver_overlay": self.overlay, "status": status,
                    "cycles_completed": len(values)}
        (folder / "run.json").write_text(json.dumps(manifest), encoding="utf-8")


class DecisionRules(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.runs = Runs(Path(self.directory.name))

    def tearDown(self):
        self.directory.cleanup()

    def evaluate(self):
        return at.evaluate(at.load_all(self.runs.root))

    def write_consistent(self, skip=()):
        if "R1" not in skip:
            self.runs.write("R1", CONTROL, loads=[4.6] + [0.0] * 19, overlaps=[2.4] + [0.0] * 19)
        if "R2" not in skip:
            self.runs.write("R2", [0.9 * v for v in ARCHIVED["2p18"]], overlaps=[2.3] * 20)
        if "R3" not in skip:
            self.runs.write("R3", [1.1 * v for v in ARCHIVED["1p09"]])

    def test_archived_runs_match_the_published_intervals(self):
        report = self.evaluate()
        window = report["runs"]["2p18"]["window"]
        self.assertAlmostEqual(window["mean_um"], -124.2, places=1)
        self.assertAlmostEqual(window["ci95_half_um"], 41.0, places=1)
        self.assertEqual(report["conclusion"]["level"], "none")

    def test_registered_case_names_match_the_archive(self):
        receipts = at.read_json(at.ARCHIVE / "inputs/provenance.json")
        for label, plan in at.ARCHIVED.items():
            self.assertEqual(at.case_name(plan), receipts[label]["case"])

    def test_consistent_runs_give_the_full_conclusion(self):
        self.write_consistent()
        report = self.evaluate()
        self.assertTrue(report["C1"]["pass"] and report["C2"]["pass"] and report["C3"]["pass"])
        self.assertEqual(report["conclusion"]["level"], "magnitude+control")
        self.assertEqual(report["conclusion"]["time_steps"], 3)
        self.assertEqual(report["conclusion"]["stiffness_multiples"], [2, 4])

    def test_halved_transport_under_stiffer_contact_fails_magnitude(self):
        self.write_consistent(skip=("R2",))
        self.runs.write("R2", [0.4 * v for v in ARCHIVED["2p18"]])
        report = self.evaluate()
        self.assertTrue(report["C1"]["pass"])
        self.assertFalse(report["C2"]["pass"])
        self.assertEqual(report["conclusion"]["level"], "direction+control")

    def test_control_touching_the_wall_fails_c3(self):
        self.write_consistent(skip=("R1",))
        loads = [4.6] + [0.0] * 5 + [0.3] + [0.0] * 13
        self.runs.write("R1", CONTROL, loads=loads, overlaps=[0.5] * 20)
        self.assertEqual(self.evaluate()["conclusion"]["level"], "magnitude")

    def test_missing_or_stopped_stiffness_run_blocks_any_conclusion(self):
        self.write_consistent(skip=("R2",))
        self.assertEqual(self.evaluate()["conclusion"]["level"], "none")
        self.runs.write("R2", ARCHIVED["2p18"][:14], status="hard_stop")
        self.assertEqual(self.evaluate()["conclusion"]["level"], "none")

    def test_overlap_above_the_limit_rejects_a_run(self):
        self.write_consistent(skip=("R2",))
        self.runs.write("R2", ARCHIVED["2p18"], overlaps=[3.0] * 19 + [5.2])
        report = self.evaluate()
        self.assertFalse(report["C4"]["R2"])
        self.assertEqual(report["conclusion"]["level"], "none")

    def test_partial_third_time_step_sets_the_common_window(self):
        self.write_consistent(skip=("R3",))
        self.runs.write("R3", ARCHIVED["1p09"][:12], status="running")
        report = self.evaluate()
        self.assertEqual(report["C2"]["common_cycles"], 12)
        self.assertEqual(report["conclusion"]["time_steps"], 3)

    def test_without_third_time_step_only_two_are_claimed(self):
        self.write_consistent(skip=("R3",))
        self.assertEqual(self.evaluate()["conclusion"]["time_steps"], 2)

    def test_unregistered_input_change_is_refused(self):
        def widen_band(common):
            common["shared"]["contact"]["activation_distance_m"] = 2e-7
        self.runs.write("R2", ARCHIVED["2p18"], edit=widen_band)
        with self.assertRaisesRegex(ValueError, "activation_distance_m"):
            self.evaluate()

    def test_friction_check(self):
        self.write_consistent()
        self.runs.write("R4", [2.0 + (-1) ** i for i in range(20)], loads=[12.0] * 20)
        self.assertEqual(self.evaluate()["friction"]["verdict"], "friction-driven")
        shutil.rmtree(self.runs.root / "R4")
        self.runs.write("R4", ARCHIVED["2p18"])
        self.assertEqual(self.evaluate()["friction"]["verdict"], "friction-independent")

    def test_stopped_friction_run_is_reported_as_not_accepted(self):
        self.write_consistent()
        self.assertEqual(self.evaluate()["friction"]["verdict"], "not run")
        self.runs.write("R4", ARCHIVED["2p18"][:9], status="hard_stop")
        self.assertEqual(self.evaluate()["friction"]["verdict"], "not accepted")

    def test_control_drift_threshold(self):
        self.write_consistent(skip=("R1",))
        self.runs.write("R1", [-31.4] + [12.0] * 19, loads=[4.6] + [0.0] * 19)
        report = self.evaluate()
        self.assertAlmostEqual(report["C3"]["mean_um"], fmean([12.0] * 16))
        self.assertFalse(report["C3"]["pass"])


if __name__ == "__main__":
    unittest.main()
