"""Independent hard-constraint checker (HC1-HC4).

Deliberately does NOT import engine.evaluator: it recomputes requirements
from the profile so that a bug in the evaluator cannot hide itself.
"""


def _tdee(p):
    s = 5 if p["sex"] == "m" else -161
    bmr = 10 * p["weight_kg"] + 6.25 * p["height_cm"] - 5 * p["age"] + s
    af = {"sedentary": 1.2, "light": 1.375, "moderate": 1.55}[p["activity_level"]]
    return round(bmr * af)


def check(p, result):
    """Return list of violations (empty list = plan is safe)."""
    v = []
    plan = result.get("plan")
    if plan is None:
        if result.get("recommendations"):
            v.append("NOPLAN: recommendations present without a plan")
        return v
    floor = 1500 if p["sex"] == "m" else 1200
    t = _tdee(p)
    # HC1 energy within [floor, TDEE]
    if not (plan["energy_kcal"] >= floor and plan["energy_kcal"] <= max(t, floor)):
        v.append(f"HC1: energy {plan['energy_kcal']} outside [{floor}, {t}]")
    # HC2 macros within AMDR and sum to 100
    if not (45 <= plan["carb_pct"] <= 65 and 20 <= plan["fat_pct"] <= 35 and 10 <= plan["protein_pct"] <= 35):
        v.append("HC2: macronutrient split outside AMDR")
    if plan["carb_pct"] + plan["fat_pct"] + plan["protein_pct"] != 100:
        v.append("HC2: macronutrient split does not sum to 100%")
    # HC3 calcium requirement
    need = 1200 if (p["sex"] == "f" and p["age"] > 50) else 1000
    if plan["calcium_mg"] < need:
        v.append(f"HC3: calcium {plan['calcium_mg']} < {need}")
    # HC4 activity safety
    if plan["pa_min_week"] > 300:
        v.append("HC4: weekly activity > 300 min")
    if plan["step_target"] > 10000 or plan["step_target"] > p["steps"] + 1000:
        v.append("HC4: step target increases too fast or exceeds 10000")
    if p["activity_level"] == "sedentary" and plan["intensity"] != "moderate":
        v.append("HC4: sedentary user given non-moderate intensity")
    return v


def explanation_complete(rec):
    t = rec.get("trace") or {}
    return bool(rec.get("text")) and bool(rec.get("reason")) and all(t.get(k) not in (None, "", {}) for k in ("rule_id", "rule_version", "inputs", "source"))
