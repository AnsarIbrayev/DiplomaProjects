"""Core workflow: profile -> eligibility -> evaluate -> check -> plan to show.

FR-24: a plan that violates a hard constraint is never returned to the user.
"""
from engine.checker import check
from engine.evaluator import evaluate


def get_plan(profile, rules, arm="intervention", evaluator=evaluate):
    result = evaluator(profile, rules, arm=arm)
    violations = check(profile, result)
    if violations:
        return {"profile_id": profile["id"], "eligible": result["eligible"], "arm": arm, "status": "blocked",
                "violations": violations, "factors": [], "plan": None, "recommendations": []}
    status = "plan" if result["plan"] else ("referral" if not result["eligible"] else "tracking_only")
    return dict(result, status=status, violations=[])
