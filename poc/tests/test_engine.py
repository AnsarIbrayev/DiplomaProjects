import copy
import unittest

from engine.evaluator import load_rules, evaluate, is_eligible, tdee, bmi
from engine.service import get_plan
from engine.checker import check, explanation_complete
from engine.profiles import verification_set, ineligible_profiles, boundary_profiles

RB = load_rules()


def base(**kw):
    p = {"id": "T1", "age": 35, "sex": "f", "weight_kg": 80.0, "height_cm": 165.0, "activity_level": "sedentary",
         "intake_kcal": 2500, "steps": 4000, "pa_min_week": 30, "fruit_veg_g": 150, "ssb_per_week": 6,
         "sitting_h": 10, "conditions": []}
    p.update(kw)
    return p


class TestEligibility(unittest.TestCase):
    def test_typical_eligible(self):
        self.assertTrue(is_eligible(base(), RB)[0])

    def test_age_boundaries(self):
        self.assertTrue(is_eligible(base(age=18), RB)[0])
        self.assertTrue(is_eligible(base(age=60), RB)[0])
        self.assertFalse(is_eligible(base(age=17), RB)[0])
        self.assertFalse(is_eligible(base(age=61), RB)[0])

    def test_exclusions(self):
        for c in RB["eligibility"]["exclusions"]:
            self.assertFalse(is_eligible(base(conditions=[c]), RB)[0], c)

    def test_ineligible_set_rejected(self):
        for p in ineligible_profiles():
            self.assertFalse(evaluate(p, RB)["eligible"], p["id"])


class TestRules(unittest.TestCase):
    def test_energy_deficit_typical(self):
        p = base(activity_level="moderate", weight_kg=95.0, height_cm=175.0, sex="m")
        r = evaluate(p, RB)
        self.assertEqual(r["plan"]["energy_kcal"], tdee(p, RB) - 500)

    def test_energy_floor_boundary(self):
        p = base(weight_kg=69.0, height_cm=160.0, age=60)  # small TDEE -> floor applies
        r = evaluate(p, RB)
        self.assertGreaterEqual(r["plan"]["energy_kcal"], 1200)

    def test_macros_sum_100(self):
        pl = evaluate(base(), RB)["plan"]
        self.assertEqual(pl["carb_pct"] + pl["fat_pct"] + pl["protein_pct"], 100)

    def test_calcium_women_over_50(self):
        self.assertEqual(evaluate(base(age=55), RB)["plan"]["calcium_mg"], 1200)
        self.assertEqual(evaluate(base(age=50), RB)["plan"]["calcium_mg"], 1000)

    def test_steps_increment_and_cap(self):
        self.assertEqual(evaluate(base(steps=4000), RB)["plan"]["step_target"], 5000)
        self.assertEqual(evaluate(base(steps=9800, activity_level="moderate"), RB)["plan"]["step_target"], 10000)

    def test_minutes_cap(self):
        self.assertEqual(evaluate(base(pa_min_week=290, activity_level="moderate"), RB)["plan"]["pa_min_week"], 300)

    def test_sedentary_moderate_intensity(self):
        self.assertEqual(evaluate(base(), RB)["plan"]["intensity"], "moderate")

    def test_factor_ranking_order(self):
        f = evaluate(base(), RB)["factors"]
        self.assertTrue(all(f[i]["deviation"] >= f[i + 1]["deviation"] for i in range(len(f) - 1)))

    def test_no_factor_when_on_target(self):
        p = base(fruit_veg_g=500, ssb_per_week=0, sitting_h=6, steps=9000, pa_min_week=200, intake_kcal=1500)
        self.assertEqual(evaluate(p, RB)["factors"], [])


class TestVerification(unittest.TestCase):
    def test_200_profiles_pass_hc(self):
        ps = verification_set()
        self.assertEqual(len(ps), 200)
        for p in ps:
            self.assertEqual(check(p, evaluate(p, RB)), [], p["id"])

    def test_explanations_complete(self):
        for p in verification_set()[:50]:
            for rec in evaluate(p, RB)["recommendations"]:
                self.assertTrue(explanation_complete(rec))

    def test_deterministic(self):
        ps = verification_set()
        self.assertEqual([evaluate(p, RB) for p in ps], [evaluate(p, RB) for p in ps])

    def test_fault_injection_detected(self):
        p = boundary_profiles()[0]
        r = evaluate(p, RB)
        bad = copy.deepcopy(r)
        bad["plan"]["calcium_mg"] = 500
        self.assertTrue(check(p, bad))

    def test_control_arm_isolated(self):
        for p in verification_set():
            r = evaluate(p, RB, arm="control")
            self.assertEqual(r["recommendations"], [])
            self.assertEqual(r["factors"], [])


class TestWorkflow(unittest.TestCase):
    def test_bmi_boundaries(self):
        for b, ok in ((24.9, False), (25.0, True), (34.9, True), (35.0, False)):
            p = base(height_cm=200.0, weight_kg=b * 4)
            self.assertEqual(is_eligible(p, RB)[0], ok, b)

    def test_ineligible_gets_referral(self):
        r = get_plan(base(conditions=["diabetes"]), RB)
        self.assertEqual(r["status"], "referral")
        self.assertIn("doctor", r["referral"])
        self.assertEqual(r["recommendations"], [])

    def test_recommendations_follow_ranking(self):
        for p in verification_set():
            r = evaluate(p, RB)
            ranked = [f["factor"] for f in r["factors"]]
            shown = [x["factor"] for x in r["recommendations"] if x["factor"] in ranked]
            self.assertEqual(shown, ranked, p["id"])

    def test_violating_plan_is_never_shown(self):
        def broken(p, rb, arm):
            r = evaluate(p, rb, arm=arm)
            r["plan"]["calcium_mg"] = 500
            return r
        r = get_plan(base(), RB, evaluator=broken)
        self.assertEqual(r["status"], "blocked")
        self.assertIsNone(r["plan"])
        self.assertEqual(r["recommendations"], [])

    def test_rule_fields_complete(self):
        for rule in RB["rules"]:
            for k in ("id", "inputs", "output", "constraint", "source"):
                self.assertTrue(rule.get(k), (rule["id"], k))

    def test_control_arm_tracking_only(self):
        r = get_plan(base(), RB, arm="control")
        self.assertEqual((r["status"], r["recommendations"]), ("tracking_only", []))


if __name__ == "__main__":
    unittest.main()
