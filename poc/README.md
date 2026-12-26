# PoC: rule engine and hard-constraint verification (Capstone Assignment 2)

Technical question: can a declarative, versioned rule base produce, for every eligible user profile,
a plan that satisfies hard constraints HC1–HC4, with a complete explanation for every recommendation,
reproducibly, while giving control-arm and ineligible users no recommendations?

## Run (Python 3.10+, no extra packages)

```bash
cd poc
python -m unittest discover -s tests -t .   # 18 automated tests
python run_poc.py                           # 200 profiles -> reports/verification-report.md
```

## Structure

- `rules/rules_v1.json` — rule base v1.0.0 (10 rules + eligibility, each with source; (T) = team-set value awaiting supervisor approval)
- `engine/evaluator.py` — eligibility, TDEE, factor ranking, plan with rule trace
- `engine/checker.py` — independent HC1–HC4 checker (does not import the evaluator)
- `engine/profiles.py` — 16 boundary + 184 random synthetic profiles (seed 42), 9 ineligible profiles
- `run_poc.py` — batch verification, reproducibility hash, fault injection, baseline isolation
- `tests/test_engine.py` — unit and verification tests

Synthetic data only; no participant data. Not a clinical tool.
