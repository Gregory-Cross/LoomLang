# 0137 handoff

**PASS for the bounded Natural model only.** 42/42 observations, including the empty/ASCII rejection distinction; 36/36 normalized canonical reparses; 114 recorded divisions and six distinct fault classes detected. Native execution, the existing corpus and independent review were not run.

- `FIXTURES.json`: exact inputs in text and UTF-8 hex.
- `PREDICTIONS.json` and `PREDICTIONS.log`: frozen mathematical oracle and its pre-check hashes.
- `GROUPS.json`: actual model results, quotient limbs, reparse evidence, controls and counts.
- `PREDICT.py`, `CHECK.py`, `CHECK.log`: standalone replay and executed evidence.
- `VERIFY_PUBLIC.sh`, `PUBLIC_VERIFY.log`: pinned read-only source acquisition and verification.

Lessons: Demonstrating output width needs a lower group smaller than nine digits. A nonzero low group with a zero between it and the highest group also distinguishes dropping interior zeroes from trimming the high end.

New ideas: For an independent replay, use right-to-left byte slicing on the frozen canonical answers and reconstitute each quotient from its recorded little-endian limbs. Do not execute the author model. No native or repository change is proposed.
