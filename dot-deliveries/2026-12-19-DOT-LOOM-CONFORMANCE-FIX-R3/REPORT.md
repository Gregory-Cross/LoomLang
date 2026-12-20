# PARTIAL | R3 rejects all five false-field cases and recognizes all five intended plants

**SOURCE.** R2 credited all five malformed synthetic observations; R3 refused all five and recognized all five source-derived intended observations. The earlier offset and R2 result controls passed again, and default exits did not change in the paired replay. Windows-native builds, actual driver census and plants, real ordinary OCaml runs, compiled M2 and external-reader audit were **NOT RUN**. This is author evidence for independent review only.

## Shared cause

**SOURCE.** R2's `compiler/conformance_compare.py:82–87,115–130` records differences in value, event and path even when the actual field is JSON false. R2's `compiler/conformance.py:223–231` selects errors by field, checks for a parsed report and a passing roster, and treats any non-null actual value as detection unless one of four dedicated verifiers overrides it. `compiler/conformance.py:314–323,337–338` wires those overrides into the persisted verdict and optional success exit. **INFERENCE.** The fallback checks that something differed, not that the named fault produced the proper observation. Preserving every field except one Boolean false keeps the fixture and boundary intact but triggers the false award. A Boolean blacklist would still accept a different well-formed event, path or value.

## Five controls

| Native plant | INFERENCE: expected report from the pinned source | SOURCE: old → R3 opt-in, single false field |
|---|---|---|
| `wrong-call-debit` | The zero-cost call enters `id` after two paid ticks and stops at its variable read: definition 1, root path, byte 28, unpaid work 1. | 0 → 1 |
| `argument-order` | Right-first evaluation stops at the original left variable: definition 0, path [0,0], byte 20, unpaid work 1. | 0 → 1 |
| `tuple-order` | Reverses the two returned values to (2,1); graph IDs follow the new visit order. | 0 → 1 |
| `wrong-sum` | The paid carry case returns 18446744073709551614; the one-short companion still stops before construction. | 0 → 1 |
| `wrong-product` | Addition instead of multiplication returns 36893488147419103232 under the unchanged multiplication tariff. | 0 → 1 |

**SOURCE.** These deductions use `compiler/{CONFORMANCE.md,eval_build.py,conformance_subject.py}`, `compiler/src/{eval.ml,primitives.ml,run_record.ml}` and the pinned driver/conformance fixtures. The five intended controls all return opt-in 0 on both versions. Each false-field trial stays at the expected boundary. Per case the additional replay tests an unrelated well-formed value, malformed evidence close to the plant, wrong profile, dirty channel, intact baseline, and absent report. The corrupted companion prevents credit for wrong-sum alone. Both arithmetic cases ran the bound decimal oracle; the native source plants were staged, not compiled. The suite uses 41 synthetic native trials per version, plus seven harness evidence controls with healthy and corrupted baselines and three roster controls.

## Scope and handoff

**PROPOSED.** Make a verified observation mandatory for each named case. For the five native plants, bind the exact report, exit, other channel, build identity, selected roster and the named mismatch. Leave the existing dedicated offset and R2 result verifiers intact. The already-existing seven in-harness transforms now require the exact native baseline and bound expected candidate, rather than leaving a second generic fallback. Their legitimate verdicts and the separate roster-only checks are preserved. This does not establish independent custody of the child process or first-diagnostic priority.

**SOURCE.** Only `compiler/conformance.py` differs from the sealed R2 postimages. `F3-R3-HUNKS.diff` lists three hunks: complete case verifiers, removal of field-only fallback, and wiring of the two verifier branches. The five other postimages are byte-identical, including F5. Forward application matched all six sealed postimages; reverse application restored the clean pin `e0ab48a8f18b6a277d2e8451e4d0d7a22f101904`. No matching fix or open item was found under the pin's `compiler/{m1,m2}/OPEN-ITEM.md`, `reference/ocaml/OPEN-ITEM.md` or `docs/design/DECISIONS.md`.

**SOURCE.** Reproduce with `python -B tests/f3_full_controls.py R2_CHECKOUT R2` and `python -B tests/f3_full_controls.py R3_CHECKOUT R3`. The earlier controls are `tests/f3_result_plants.py R3_CHECKOUT R2` (expected R2 verdicts) and `tests/regression.py R3_CHECKOUT`; F5 takes pinned checkout, sealed 0080 checker and current checker paths. The timestamped logs show all runs.

**PROPOSED.** Independently verify the five deduced reports against pinned Windows captures before installing. A byte mismatch in any deduced fixture is a failed control, not grounds to weaken the detector.
