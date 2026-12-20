# PARTIAL | R2 repairs all three reproduced F3 verdict errors

**SOURCE.** In desk replay, R2 recognizes both intended zero-debit returns that R1 missed and rejects the malformed refusal that R1 credited. The valid +1 offset still wins; absent, null and malformed offset observations still lose. Pinned Windows builds, the native driver census, real ordinary runs and compiled M2 comparison were **NOT RUN**. This is author evidence for independent review, not installation.

| Control | Premise and contrast | R1 → R2 opt-in exit |
|---|---|---|
| `wrong-read-debit` | **SOURCE:** `compiler/eval_build.py` substitutes Return for Variable. The fixture spends its sole unit at entry. **INFERENCE:** With the planted zero-cost read, it returns 4 at exit 0, used 1 and remaining 0. The missing stop event is then genuine evidence, not a missing report. | **SOURCE:** 1 → 0 |
| `wrong-debit` | **SOURCE:** `compiler/eval_build.py` plants a free wrong-kind edge; `compiler/fixtures/driver/cases.jsonl` binds the paid prefix at 3 of 5. **INFERENCE:** The planted completion returns none at exit 0, with 2 remaining and no stop invoice. | **SOURCE:** 1 → 0 |
| `wrong-cause`, JSON false for the code | **SOURCE:** The plant in `compiler/driver_build.py` changes only the refusal cause to `invoke.arguments.duplicate_flag`. The synthetic Boolean code reproduces R1's false detection. **PROPOSED:** Count only the exact alternate refusal. | **SOURCE:** malformed 0 → 1; exact alternate 0 → 0 |

**PROPOSED.** In `compiler/conformance.py` only, bind the three control IDs, their evidence field and child exit to a complete expected variant report. Compare the observed bytes and require the expected boundary and clean other channel. The two valid returns may lack the specific stop fact or invoice being compared. A missing capture cannot substitute for a valid return. The offset helper, other named controls, roster-only handling and default exit path are unchanged. This is not a full audit of all other named detectors.

**SOURCE.** The actual Python driver comparison, projections and decision path ran with synthetic child captures: 26 result controls and 14 previous offset controls per arm, with identical default exits. Extra controls include same-boundary wrong facts/values, altered balances, wrong exit or channel and an absent report. Both debit plants were staged, not compiled. All previous F1, F2, F4 and F5 desk checks in the 0090 regression replayed; F5's 28 malformed observations were refused again. No matching fix or open item was found under the pin's `compiler/{m1,m2}/OPEN-ITEM.md`, `reference/ocaml/OPEN-ITEM.md` or `docs/design/DECISIONS.md`.

**SOURCE.** `F3-R2-HUNKS.diff` lists the three hunks relative to R1: add the result templates and verifier, extend the detector argument, derive credit for those three targets, and pass the checked observation to the receipt. Every other R1 postimage is byte-identical; inside `conformance.py` the listed hunks are the entire delta. The whole patch applied from `e0ab48a8f18b6a277d2e8451e4d0d7a22f101904` and reversed to a clean pin. All six applied files matched the packaged postimages.

**SOURCE.** Replay `python -B tests/f3_result_plants.py R1_CHECKOUT R1` and the same command with `R2_CHECKOUT R2`, then `python -B tests/regression.py CHECKOUT` on both. The preserved F5 test takes the pinned checkout, the sealed 0080 checker path and the R2 checker path as arguments. See `logs/` for the actual runs.

**PROPOSED.** Independently review R2, then run the protected Windows replay with the three actual plants, valid and malformed offset captures, the normal census, and both ordinary starts. A synthetic capture establishes the checker decision, not the emitted bytes of a native build.
