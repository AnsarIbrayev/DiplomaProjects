"""Synthetic profile generator: boundary profiles + stratified random profiles (fixed seed)."""
import random

CONDS = ["diabetes", "cardiovascular_disease", "pregnancy", "weight_loss_medication", "parq_positive"]


def _height_for_bmi(weight, b):
    return round(((weight / b) ** 0.5) * 100, 1)


def boundary_profiles():
    """Edge cases around eligibility and constraint boundaries."""
    out = []
    i = 0
    for age in (18, 60):
        for sex in ("f", "m"):
            for b in (25.0, 34.9):
                for lvl in ("sedentary", "moderate"):
                    w = 70.0 if sex == "f" else 85.0
                    i += 1
                    out.append({"id": f"B{i:03d}", "age": age, "sex": sex, "weight_kg": w,
                                "height_cm": _height_for_bmi(w, b + (0.04 if b == 25.0 else -0.04)),
                                "activity_level": lvl, "intake_kcal": 2600, "steps": 9500 if lvl == "moderate" else 2000,
                                "pa_min_week": 290 if lvl == "moderate" else 0, "fruit_veg_g": 100,
                                "ssb_per_week": 7, "sitting_h": 11, "conditions": []})
    return out  # 16 profiles


def random_profiles(n, seed=42):
    rnd = random.Random(seed)
    out = []
    for k in range(n):
        sex = "f" if k % 2 == 0 else "m"
        age = rnd.randint(18, 60)
        b = round(rnd.uniform(25.2, 34.7), 1)
        w = round(rnd.uniform(60, 90) if sex == "f" else rnd.uniform(75, 115), 1)
        out.append({"id": f"S{k + 1:03d}", "age": age, "sex": sex, "weight_kg": w, "height_cm": _height_for_bmi(w, b),
                    "activity_level": rnd.choice(["sedentary", "light", "moderate"]),
                    "intake_kcal": rnd.randint(1500, 3600), "steps": rnd.randint(1500, 12000),
                    "pa_min_week": rnd.randint(0, 320), "fruit_veg_g": rnd.randint(0, 600),
                    "ssb_per_week": rnd.randint(0, 14), "sitting_h": round(rnd.uniform(4, 13), 1), "conditions": []})
    return out


def ineligible_profiles():
    base = {"sex": "f", "weight_kg": 80.0, "activity_level": "light", "intake_kcal": 2200, "steps": 5000,
            "pa_min_week": 60, "fruit_veg_g": 200, "ssb_per_week": 3, "sitting_h": 9}
    out = [dict(base, id="X001", age=17, height_cm=170.0, conditions=[]),
           dict(base, id="X002", age=61, height_cm=170.0, conditions=[]),
           dict(base, id="X003", age=30, height_cm=_height_for_bmi(80.0, 24.9), conditions=[]),
           dict(base, id="X004", age=30, height_cm=_height_for_bmi(80.0, 35.0), conditions=[])]
    for j, c in enumerate(CONDS):
        out.append(dict(base, id=f"X{5 + j:03d}", age=40, height_cm=160.0, conditions=[c]))
    return out


def verification_set():
    """200 eligible profiles: 16 boundary + 184 stratified random."""
    return boundary_profiles() + random_profiles(184)
