# PoC: rule engine and hard-constraint verification (Capstone Assignment 2)

Technical question: can a declarative, versioned rule base produce, for every eligible user profile,
a plan that satisfies hard constraints HC1–HC4, with a complete explanation for every recommendation,
reproducibly, while giving control-arm and ineligible users no recommendations?

## Run (Python 3.10+, no extra packages)

```bash
cd poc
python -m unittest discover -s tests -t .   # 24 automated tests
python run_poc.py                           # 200 profiles -> reports/verification-report.md
python demo.py                              # core workflow, one profile (also: demo.py control, demo.py ineligible)
```

## Structure

- `rules/rules_v1.json` — rule base v1.1.0 (10 rules + eligibility, each with inputs, output, constraint, source; (T) = team-set value awaiting supervisor approval)
- `engine/evaluator.py` — eligibility, TDEE, factor ranking, plan with rule trace
- `engine/checker.py` — independent HC1–HC4 checker (does not import the evaluator)
- `engine/service.py` — core workflow; blocks any plan that violates a constraint (FR-24)
- `demo.py`, `sample_profile.json` — thin end-to-end run
- `engine/profiles.py` — 16 boundary + 184 random synthetic profiles (seed 42), 9 ineligible profiles
- `run_poc.py` — batch verification, reproducibility hash, fault injection, baseline isolation
- `tests/test_engine.py` — unit and verification tests

Synthetic data only; no participant data. Not a clinical tool.

## Known limitation

The factor ranking uses different scales per factor: sugary drinks rank first in 94 of 200 profiles. Backlog item PB-06.
