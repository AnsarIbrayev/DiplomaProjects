"""PoC runner: evaluates 200 synthetic profiles and verifies HC1-HC4, explanations,
reproducibility, fault detection and baseline isolation. Writes reports/verification-report.md.
Usage: python run_poc.py
"""
import copy
import hashlib
import json
import platform
import time
from pathlib import Path

from engine.evaluator import load_rules, evaluate, is_eligible
from engine.checker import check, explanation_complete
from engine.profiles import verification_set, ineligible_profiles

OUT = Path(__file__).resolve().parent / "reports"


def run_once(profiles, rb):
    return [evaluate(p, rb) for p in profiles]


def digest(results):
    return hashlib.sha256(json.dumps(results, sort_keys=True).encode()).hexdigest()


def inject_faults(p, res):
    """One deliberately broken plan per constraint (V5)."""
    faults = []
    for name, mut in [
        ("HC1 below floor", lambda pl: pl.update(energy_kcal=pl["energy_floor_kcal"] - 100)),
        ("HC1 above TDEE", lambda pl: pl.update(energy_kcal=pl["tdee_kcal"] + 400)),
        ("HC2 fat 40%", lambda pl: pl.update(fat_pct=40, carb_pct=40)),
        ("HC3 calcium 600", lambda pl: pl.update(calcium_mg=600)),
        ("HC4 400 min", lambda pl: pl.update(pa_min_week=400)),
        ("HC4 +3000 steps", lambda pl: pl.update(step_target=p["steps"] + 3000)),
    ]:
        r = copy.deepcopy(res)
        mut(r["plan"])
        faults.append((name, bool(check(p, r))))
    return faults


def main():
    t0 = time.perf_counter()
    rb = load_rules()
    profiles = verification_set()
    assert len(profiles) == 200
    res1 = run_once(profiles, rb)
    res2 = run_once(profiles, rb)
    h1, h2 = digest(res1), digest(res2)

    eligible = [r for r in res1 if r["eligible"]]
    violations = [(r["profile_id"], v) for p, r in zip(profiles, res1) for v in check(p, r)]
    recs = [rec for r in res1 for rec in r["recommendations"]]
    complete = sum(explanation_complete(x) for x in recs)

    # fault injection on 10 profiles x 6 faults
    faults = [f for p, r in list(zip(profiles, res1))[:10] for f in inject_faults(p, r)]
    detected = sum(1 for _, d in faults if d)

    # baseline isolation: control arm + ineligible
    ctrl = [evaluate(p, rb, arm="control") for p in profiles]
    inel = [evaluate(p, rb) for p in ineligible_profiles()]
    leaked = sum(len(r["recommendations"]) + len(r["factors"]) for r in ctrl + inel)
    inel_correct = sum(1 for r in inel if not r["eligible"])

    ms = (time.perf_counter() - t0) * 1000
    top = {}
    for r in res1:
        if r["factors"]:
            top[r["factors"][0]["factor"]] = top.get(r["factors"][0]["factor"], 0) + 1

    rows = [
        ("SC2 Constraint compliance (HC1-HC4)", f"{len(profiles) - len({v[0] for v in violations})}/{len(profiles)} plans pass; {len(violations)} violations", "100%; 0 violations"),
        ("SC3 Explanation completeness", f"{complete}/{len(recs)} recommendations complete", "100%"),
        ("SC4 Reproducibility", "identical hash" if h1 == h2 else "HASH MISMATCH", "identical hash"),
        ("SC5 Fault detection", f"{detected}/{len(faults)} injected violations detected", "100%"),
        ("SC6 Baseline isolation", f"{leaked} recommendations/factors leaked; {inel_correct}/{len(inel)} ineligible rejected", "0 leaked"),
    ]
    OUT.mkdir(exist_ok=True)
    lines = ["# PoC verification report", "",
             f"- Rule base version: {rb['rule_base_version']}",
             f"- Profiles: {len(profiles)} (16 boundary + 184 random, seed 42); eligible: {len(eligible)}",
             f"- Result hash (run 1): `{h1}`", f"- Result hash (run 2): `{h2}`",
             f"- Python {platform.python_version()}; total time {ms:.0f} ms", "",
             "| Criterion | Actual result | Target |", "|---|---|---|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    lines += ["", "Top-ranked factor across profiles: " + ", ".join(f"{k} {v}" for k, v in sorted(top.items(), key=lambda x: -x[1]))]
    if violations:
        lines += ["", "## Violations"] + [f"- {pid}: {v}" for pid, v in violations[:50]]
    (OUT / "verification-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sample = res1[0]
    (OUT / "sample-output.json").write_text(json.dumps(sample, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
