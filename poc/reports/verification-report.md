# PoC verification report

- Rule base version: 1.1.0
- Profiles: 200 (16 boundary + 184 random, seed 42); eligible: 200
- Result hash (run 1): `6ebf208713182bce98b88a1b41255eba7b60b1a8db0a3ab726a912009fb4869b`
- Result hash (run 2): `6ebf208713182bce98b88a1b41255eba7b60b1a8db0a3ab726a912009fb4869b`
- Python 3.13.18; total time 27 ms

| Criterion | Actual result | Target |
|---|---|---|
| SC2 Constraint compliance (HC1-HC4) | 200/200 plans pass; 0 violations | 100%; 0 violations |
| SC3 Explanation completeness | 1404/1404 recommendations complete | 100% |
| SC4 Reproducibility | identical hash | identical hash |
| SC5 Fault detection | 60/60 injected violations detected | 100% |
| SC6 Baseline isolation | 0 recommendations/factors leaked; 9/9 ineligible rejected | 0 leaked |

Top-ranked factor across profiles: sugary_drinks 94, fruit_veg 43, activity_minutes 24, energy 19, steps 12, sitting 7
