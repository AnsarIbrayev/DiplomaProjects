"""Rule evaluator: ranks deviating factors and builds an explained plan.

Deterministic: same profile + same rule base version -> same output.
Every recommendation carries a trace: rule id, rule base version, inputs, source.
"""
import json
from pathlib import Path

RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "rules_v1.json"


REFERRAL = "This app cannot give you recommendations. Please talk to a doctor. You can still use the diary."


def load_rules(path=RULES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _rule(rb, rid):
    for r in rb["rules"]:
        if r["id"] == rid:
            return r
    raise KeyError(rid)


def bmi(p):
    h = p["height_cm"] / 100.0
    return round(p["weight_kg"] / (h * h), 1)


def is_eligible(p, rb):
    e = rb["eligibility"]
    if not (e["age_min"] <= p["age"] <= e["age_max"]):
        return False, "age outside 18-60"
    b = bmi(p)
    if not (e["bmi_min"] <= b <= e["bmi_max"]):
        return False, f"BMI {b} outside 25.0-34.9"
    hit = [c for c in p.get("conditions", []) if c in e["exclusions"]]
    if hit:
        return False, "exclusion: " + ", ".join(hit)
    return True, "eligible"


def tdee(p, rb):
    r = _rule(rb, "R-EN-01")
    s = 5 if p["sex"] == "m" else -161
    bmr = 10 * p["weight_kg"] + 6.25 * p["height_cm"] - 5 * p["age"] + s
    return round(bmr * r["activity_factor"][p["activity_level"]])


def _trace(rb, rid, inputs):
    r = _rule(rb, rid)
    return {"rule_id": rid, "rule_version": rb["rule_base_version"], "inputs": inputs, "source": r["source"]}


def rank_factors(p, rb):
    """Score each modifiable factor by its relative deviation from the guideline target."""
    scores = []
    t = tdee(p, rb)
    surplus = max(0, p["intake_kcal"] - t) / t
    scores.append(("energy", round(surplus, 3), "R-EN-01"))
    st = _rule(rb, "R-ST-01")
    scores.append(("steps", round(max(0, st["flag_below"] - p["steps"]) / st["flag_below"], 3), "R-ST-01"))
    pa = _rule(rb, "R-PA-01")
    scores.append(("activity_minutes", round(max(0, pa["target_min"] - p["pa_min_week"]) / pa["target_min"], 3), "R-PA-01"))
    fv = _rule(rb, "R-FV-01")
    scores.append(("fruit_veg", round(max(0, fv["target_g"] - p["fruit_veg_g"]) / fv["target_g"], 3), "R-FV-01"))
    ssb = _rule(rb, "R-SSB-01")
    scores.append(("sugary_drinks", round(max(0, p["ssb_per_week"] - ssb["flag_per_week"]) / 7, 3), "R-SSB-01"))
    sit = _rule(rb, "R-SIT-01")
    scores.append(("sitting", round(max(0, p["sitting_h"] - sit["flag_hours"]) / sit["flag_hours"], 3), "R-SIT-01"))
    # deterministic order: score desc, then factor name
    scores.sort(key=lambda x: (-x[1], x[0]))
    return [{"factor": f, "deviation": s, "rule_id": r} for f, s, r in scores if s > 0]


def evaluate(p, rb, arm="intervention"):
    """Return a plan. Control arm and ineligible users get no recommendations (FR-05, FR-31)."""
    ok, reason = is_eligible(p, rb)
    if not ok:
        return {"profile_id": p["id"], "eligible": False, "reason": reason, "arm": arm, "referral": REFERRAL,
                "factors": [], "plan": None, "recommendations": []}
    if arm == "control":
        return {"profile_id": p["id"], "eligible": True, "reason": "control arm: self-monitoring only", "arm": arm,
                "factors": [], "plan": None, "recommendations": []}

    t = tdee(p, rb)
    en, fl = _rule(rb, "R-EN-01"), _rule(rb, "R-EN-02")
    floor = fl["floor_m"] if p["sex"] == "m" else fl["floor_f"]
    energy = max(floor, t - en["deficit_kcal"])
    mac = _rule(rb, "R-MAC-01")
    ca = _rule(rb, "R-CA-01")
    calcium = ca["women_over_50_mg"] if (p["sex"] == "f" and p["age"] > 50) else ca["base_mg"]
    st = _rule(rb, "R-ST-01")
    steps = min(st["cap"], p["steps"] + st["increment"])
    pa = _rule(rb, "R-PA-01")
    minutes = min(pa["max_min"], max(p["pa_min_week"] + pa["weekly_increment"], 0))
    minutes = min(minutes, pa["max_min"])
    intensity = "moderate" if p["activity_level"] == "sedentary" else "moderate-to-vigorous"

    plan = {"energy_kcal": energy, "tdee_kcal": t, "energy_floor_kcal": floor,
            "carb_pct": mac["carb_pct"], "fat_pct": mac["fat_pct"], "protein_pct": mac["protein_pct"],
            "calcium_mg": calcium, "step_target": steps, "pa_min_week": minutes, "intensity": intensity}

    factors = rank_factors(p, rb)

    def rec(factor, text, reason, rid, inputs):
        return {"factor": factor, "text": text, "reason": reason, "trace": _trace(rb, rid, inputs)}

    at_floor = energy == floor
    recs = [
        rec("energy", f"Eat about {energy} kcal per day.",
            "This is the lowest intake the rules allow for you." if at_floor
            else f"You use about {t} kcal per day; this target is {t - energy} kcal lower.",
            "R-EN-02" if at_floor else "R-EN-01", {"tdee": t, "floor": floor}),
        rec("steps", f"Walk {steps} steps per day this week.",
            f"You now walk {p['steps']} steps; the target rises slowly and stops at {st['cap']}.",
            "R-ST-01", {"current_steps": p["steps"]}),
        rec("activity_minutes", f"Do {minutes} minutes of {intensity} activity this week.",
            f"You now do {p['pa_min_week']} minutes; the weekly limit is {pa['max_min']} minutes.",
            "R-PA-01", {"current_min": p["pa_min_week"], "activity_level": p["activity_level"]}),
        rec("macros", f"Split energy: carbs {mac['carb_pct']}%, fat {mac['fat_pct']}%, protein {mac['protein_pct']}%.",
            "This split is inside the recommended ranges.", "R-MAC-01", {"energy_kcal": energy}),
        rec("calcium", f"Get {calcium} mg of calcium per day.",
            "This is the recommended amount for your age and sex.", "R-CA-01", {"age": p["age"], "sex": p["sex"]}),
    ]
    names = {f["factor"] for f in factors}
    if "fruit_veg" in names:
        recs.append(rec("fruit_veg", "Add fruit and vegetables: at least 400 g per day.",
                        f"You now eat about {p['fruit_veg_g']} g per day.", "R-FV-01", {"fruit_veg_g": p["fruit_veg_g"]}))
    if "sugary_drinks" in names:
        recs.append(rec("sugary_drinks", "Replace sugary drinks with water; aim for 1 or fewer per week.",
                        f"You now have {p['ssb_per_week']} per week.", "R-SSB-01", {"ssb_per_week": p["ssb_per_week"]}))
    if "sitting" in names:
        recs.append(rec("sitting", "Stand up and move for a few minutes every 60 minutes.",
                        f"You sit about {p['sitting_h']} hours per day.", "R-SIT-01", {"sitting_h": p["sitting_h"]}))
    # FR-22: recommendations follow the factor ranking; those without a deviation come last (stable order)
    pos = {f["factor"]: i for i, f in enumerate(factors)}
    recs.sort(key=lambda r: pos.get(r["factor"], len(pos)))
    return {"profile_id": p["id"], "eligible": True, "reason": "eligible", "arm": arm,
            "factors": factors, "plan": plan, "recommendations": recs}
