"""Thin end-to-end run of the core workflow on one synthetic profile.

Usage: python demo.py                 intervention arm
       python demo.py control         control arm (self-monitoring only)
       python demo.py ineligible      profile that fails screening
"""
import json
import sys
from pathlib import Path

from engine.evaluator import load_rules
from engine.service import get_plan


def main(mode="intervention"):
    p = json.loads((Path(__file__).resolve().parent / "sample_profile.json").read_text(encoding="utf-8"))
    if mode == "ineligible":
        p["conditions"] = ["diabetes"]
    r = get_plan(p, load_rules(), arm="control" if mode == "control" else "intervention")
    print(f"Profile {p['id']} | status: {r['status']}")
    if r["status"] == "referral":
        print(r["referral"])
    if r["factors"]:
        print("Ranked factors:", ", ".join(f"{f['factor']} ({f['deviation']})" for f in r["factors"]))
    for i, x in enumerate(r["recommendations"], 1):
        t = x["trace"]
        print(f"{i}. {x['text']}\n   Why? {x['reason']} [{t['rule_id']} v{t['rule_version']}; {t['source']}]")
    if not r["recommendations"]:
        print("Recommendations shown: 0")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "intervention")
