"""Checks of the follow-up decision rules on synthetic runs. Standard library only.

    cd analysis/fiber-confinement-followup && python -B -m unittest
"""
import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyze_followup as fu  # noqa: E402

base = fu.base
FIRST = fu.load_first()


def synthetic(label, values, loads=None, overlaps=None, status="complete"):
    plan = fu.PLAN[label]
    count = len(values)
    loads = [12.0] * count if loads is None else loads
    overlaps = [3.0] * count if overlaps is None else overlaps
    return base.make_run(label, plan, base.case_name(plan), status, values, loads, overlaps)


def wiggle(mean, amplitude=20.0, count=20):
    return [mean + (amplitude if index % 2 else -amplitude) for index in range(count)]


class FrictionCheck(unittest.TestCase):
    def verdict(self, runs):
        return fu.evaluate(FIRST, runs)["M"]

    def test_reference_is_smallest_first_round_magnitude(self):
        m_ref, magnitudes = fu.reference_magnitude(FIRST)
        self.assertEqual(sorted(magnitudes), sorted(base.NARROW))
        self.assertAlmostEqual(m_ref, 124.22, places=2)

    def test_no_transport_without_friction(self):
        self.assertEqual(self.verdict({"R7": synthetic("R7", wiggle(0.0))})["verdict"],
                         "friction-required")

    def test_transport_reduced_but_present(self):
        result = self.verdict({"R7": synthetic("R7", wiggle(-40.0, 10.0))})
        self.assertEqual(result["verdict"], "friction-halves")

    def test_transport_unchanged_without_friction(self):
        result = self.verdict({"R7": synthetic("R7", wiggle(-140.0))})
        self.assertEqual(result["verdict"], "friction-independent")

    def test_hard_stop_is_not_used(self):
        run = synthetic("R7", wiggle(0.0, count=9), status="hard_stop")
        result = self.verdict({"R7": run})
        self.assertEqual((result["verdict"], result["runs"]["R7"]), ("undetermined", "not accepted"))

    def test_leaving_the_wall_is_not_used(self):
        loads = [12.0] * 19 + [0.0]
        result = self.verdict({"R7": synthetic("R7", wiggle(0.0), loads=loads)})
        self.assertEqual((result["verdict"], result["runs"]["R7"]), ("undetermined", "left the wall"))

    def test_r7_is_required(self):
        result = self.verdict({"R8": synthetic("R8", wiggle(0.0))})
        self.assertEqual(result["verdict"], "undetermined")

    def test_both_runs_must_agree(self):
        runs = {"R7": synthetic("R7", wiggle(0.0)), "R8": synthetic("R8", wiggle(-140.0))}
        self.assertEqual(self.verdict(runs)["verdict"], "undetermined")

    def test_rejected_r8_does_not_block(self):
        runs = {"R7": synthetic("R7", wiggle(0.0)),
                "R8": synthetic("R8", wiggle(0.0), overlaps=[6.0] * 20)}
        result = self.verdict(runs)
        self.assertEqual((result["verdict"], result["qualifying"]), ("friction-required", ["R7"]))


class GapCheck(unittest.TestCase):
    def gap(self, runs):
        return fu.evaluate(FIRST, runs)["G"]

    def test_robust_positive_transport(self):
        result = self.gap({"R9": synthetic("R9", wiggle(170.0, 15.0)),
                           "R10": synthetic("R10", wiggle(180.0, 15.0))})
        self.assertEqual(result["level"], "direction+magnitude")
        self.assertEqual(result["members"], ["R6", "R9", "R10"])
        self.assertEqual((result["time_steps"], result["stiffness_multiples"]), (2, [2, 4]))

    def test_r9_is_required(self):
        self.assertEqual(self.gap({"R10": synthetic("R10", wiggle(180.0))})["level"], "none")

    def test_rejected_r9_gives_no_claim(self):
        run = synthetic("R9", wiggle(170.0), overlaps=[5.5] * 20)
        self.assertEqual(self.gap({"R9": run})["level"], "none")

    def test_magnitude_beyond_twofold(self):
        result = self.gap({"R9": synthetic("R9", wiggle(400.0, 15.0))})
        self.assertEqual(result["level"], "direction")

    def test_reversed_direction(self):
        self.assertEqual(self.gap({"R9": synthetic("R9", wiggle(-50.0))})["level"], "none")


class Inputs(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_prepare_writes_registered_inputs(self):
        fu.prepare(self.tmp / "inputs")
        _, reference, _ = base.load_archived()
        for label, plan in fu.PLAN.items():
            folder = self.tmp / "inputs" / label
            common = json.loads((folder / "common.json").read_text(encoding="utf-8"))
            self.assertEqual(base.config_problems(common, reference, plan), [])
            manifest = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["case"], base.case_name(plan))

    def test_loader_reads_a_run_folder(self):
        fu.prepare(self.tmp / "inputs")
        receipts = base.read_json(base.ARCHIVE / "inputs/provenance.json")
        runs_dir = self.tmp / "runs"
        folder = runs_dir / "R7"
        shutil.copytree(self.tmp / "inputs" / "R7", folder)
        values = wiggle(0.0)
        with (folder / "p0_cycles.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["period_index", "relative_displacement_m"])
            for index, value in enumerate(values):
                writer.writerow([index, value * 1e-6])
        with (folder / "cycles.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["cycle", "dx_um", "load_duty_percent", "max_penetration_um"])
            for index, value in enumerate(values, start=1):
                writer.writerow([index, value, 12.0, 2.5])
        manifest = {"case": base.case_name(fu.PLAN["R7"]), "solver_sha256": base.SOLVER_SHA256,
                    "mode_solver_overlay": receipts["2p18"]["mode_solver_overlay"],
                    "status": "complete", "cycles_completed": 20}
        (folder / "run.json").write_text(json.dumps(manifest), encoding="utf-8")
        runs = fu.load_followup(runs_dir)
        self.assertTrue(runs["R7"]["accepted"])
        self.assertEqual(fu.evaluate(FIRST, runs)["M"]["verdict"], "friction-required")


if __name__ == "__main__":
    unittest.main()
