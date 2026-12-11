"""Synthetic checks of the follow-up rules (FOLLOWUP.md). Standard library only."""
import unittest

import analyze_followup as af
import analyze_transport as at


def run(label, plan, values, overlap=3.0, loads=None, status="complete"):
    loads = loads if loads is not None else [10.0] * len(values)
    return at.make_run(label, plan, af.case_name(plan), status, values, loads, [overlap] * len(values))


BASE = run("R2", at.PLAN["R2"], [-146.0 + (-1) ** k * 20 for k in range(20)])


class FollowupTest(unittest.TestCase):
    def test_case_names(self):
        self.assertEqual(af.case_name(af.FOLLOWUP["F1"]), "edge-g1p800-n131072-m101-k4-p20-mu0")
        self.assertEqual(af.case_name(af.FOLLOWUP["F2"]), "edge-g1p825-n131072-m101-k2-p20")
        self.assertEqual(af.case_name(af.FOLLOWUP["F3"]), "edge-g1p775-n131072-m101-k2-p20")

    def test_registered_fields_use_the_same_rule(self):
        fields = at.registered_fields(af.FOLLOWUP["F2"])
        self.assertAlmostEqual(fields["shared.channel.inner_radius_m"], 0.0065 - 0.0018250 / 2)
        self.assertEqual(fields["shared.contact.friction_coefficient"], 0.35)

    def verdict(self, values, **kw):
        runs = {"F1": run("F1", af.FOLLOWUP["F1"], values, **kw)}
        return af.evaluate(runs, BASE)["friction"]["verdict"]

    def test_transport_vanishes(self):
        self.assertEqual(self.verdict([(-1) ** k * 5.0 for k in range(20)]), "friction-driven")

    def test_transport_persists(self):
        self.assertEqual(self.verdict([-140.0 + (-1) ** k * 30 for k in range(20)]),
                         "friction-independent")

    def test_in_between(self):
        self.assertEqual(self.verdict([-80.0 + (-1) ** k * 5 for k in range(20)]), "undetermined")

    def test_rejected_run(self):
        self.assertEqual(self.verdict([-140.0] * 20, overlap=5.2), "not accepted")
        self.assertEqual(self.verdict([-140.0] * 9), "not accepted")

    def test_loading_after_cycle_5(self):
        loads = [8.0, 4.0] + [0.0] * 18
        runs = {"F2": run("F2", af.FOLLOWUP["F2"], [1.3] * 20, loads=loads)}
        self.assertFalse(af.evaluate(runs, BASE)["runs"]["F2"]["loaded_from_cycle_5"])


if __name__ == "__main__":
    unittest.main()
