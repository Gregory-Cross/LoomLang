# 0146 · Arithmetic sensitivity

**SEALED: bounded author evidence.** The mathematical prediction and event interpreter agreed on **158/158** selected runs. Independent decimal column calculation matched all **79** exact returned numerals. A full modeled observation distinguished **12/12** single changes; terminal status distinguished **7/12** and returned digits alone distinguished **4/12**. The radix group alone retained every observed distinction. Dropping it lost the low-30-bit sum change, even with both other groups retained. This is not a compiler or native run, or a price decision.

## What was fixed before testing

**SOURCE.** Eight public blobs were verified byte-for-byte at LoomLang `928720a550f0a51cc93b88a417163b16562f5a94`. `compiler/fixtures/primitives/cases.jsonl` lines 16–45, 46–165 and 166–173 supply the three selected groups. The checker read the file as data: 255 unique descriptor IDs, 158 selected rows, 79 unique funding stems, and exactly one exact and one one-less row per stem. It required exact equality of source, input and group within a pair. The selected bodies, not their IDs, gave 23 adds, 29 subtractions and 27 products. There are 79 distinct ordered (operation, left, right) keys. The eight reversed commutative pairs are listed and retained separately, as are all equal operands and reuses across other operations. The 97 unselected descriptors were not run or interpreted.

| Source location | Used for |
|---|---|
| `compiler/METER.md` 3, 7–24, 26–34, 38–42 | Provisional standing; widths and four invoice fields; structural charges; full payment, conservation and shortfall by event. |
| `compiler/PRIMITIVES.md` 7–26 | Ordered obtained operands; natural outcomes and the complete invoice even for zero/floor/short results or reuse; no construction on refusal. |
| `compiler/EVALUATOR.md` 9–17, 21–30; `compiler/src/eval.ml` 25–32, 39–64, 77–100 | Entry then left read then right literal; arithmetic paid at the parent; zero-price return at the body root. Definition index and expression paths are separate from byte offsets. |
| `compiler/src/meter.ml` 34–44, 64–97, 106–148 | Code-side provisional table, width convention, event tag, charged fields, comparison before the zero-price continuation, immutable failed balance. |
| `compiler/src/primitives.ml` 6–19; `compiler/src/natural.ml` 1–18, 95–166, 168–195 | Callback follows payment; exact natural add, floored sub and mul; bit length and decimal output are distinct from host representation. No native allocation or serializer fact is inferred from a model match. |

**INFERENCE.** The modeled theory has the natural sort with carrier ℕ and a single scalar fuel account. The result digits are observations of carrier values, not of limbs. The written read of x and the literal remain distinct even when their values are equal. On these singleton, one-definition sources, the entry site is `(0, null, null)`; the read is `(0, [0], 16)`, literal `(0, [1], 18)`, primitive and covered return `(0, [], 12)`, in (definition, path, zero-based source byte) order.

For measured widths $a=\max(1,\operatorname{bitlen}(x))$, $b=\max(1,\operatorname{bitlen}(y))$ and $m=\max(a,b)$, the arithmetic invoices $(A,R,T,W)$ and full budgets are:

| Body | Invoice | Full budget $B$ |
|---|---|---:|
| add | $(a+b,m+1,0,m)$ | $4+a+b+2m$ |
| sub | $(a+b,a,0,m)$ | $3+2a+b+m$ |
| mul | $(a+b,a+b,0,ab)$ | $3+2(a+b)+ab$ |

Both budgets $B,B-1$ were frozen before the first modeled mutation. Entry, variable read and literal pay 1 each; arithmetic pays the complete invoice; an obtained result returns for zero. The exact row returns, uses $B$, and leaves 0. The one-less row stops at the primitive, charges zero for the failed event, has used 3, leaves $B-4$, and retains every failed invoice field. The independent mathematical path used closed-form funding, repeated halving for widths and decimal columns for values. The event path tokenized the written body separately, used integer bit lengths and exact integer operations, and committed each event in order. They share data, record shape, tariff premise and model boundary; the check is not an independently implemented compiler.

## Changes and observed differences

**PROPOSED test conventions.** Each column changes exactly one rule. All other fees, frozen starting budgets, order, sites, tag, and result/stop schema stay unchanged except for consequences of that rule. Value changes apply to the paid program primitive, not the meter's own arithmetic. In M03/M04/M08 the model intentionally does not repair a now-unreliable bound. None of these changes is proposed for adoption as a tariff or evaluator law.

- M01/M02: after payment, return low 30 bits of the exact sum, or low 60 bits of the exact product, respectively. M03 uses absolute difference instead of flooring; M04 floors after reversing the two values in the paid subtraction, without swapping operands for quotation or evaluation.
- M05: set the width of zero to 0 in every natural arithmetic invoice component using it. This models the changed value-level measuring rule, not a call to the implementation's positive-width-only `natural_bits` entry (`meter.ml` 83–86). Entry/read/literal/return fees are unchanged. A now-zero arithmetic quote may commit with no debit; `sub(0,0)` and `mul(0,0)` reach that edge.
- M06–M09: substitute $\min(a,b)$ for add $W$; remove the add $R$ increment; set sub $R=b$; substitute $a+b$ for mul $W$, respectively. Recompute only the consequent invoice total and normal payment outcome. All successful operations return their old result.
- M10: use $\text{cost}\le\text{remaining}+1$ throughout, debit the full bill, and use signed remaining in this mutant alone. Once at −1 only a zero-price event can still be paid; the return can complete at −1. Conservation still holds. This is an intentionally changed balance carrier, not `Natural.sub` silently flooring debt.
- M11: require $\text{cost}<\text{remaining}$ at every quote, including a zero-price return if a zero balance could reach it. On these exact rows it stops earlier, at arithmetic. M12: on refusal debit the available remainder, possibly 0, and still return `fuel.insufficient` without constructing a value; the known requested invoice is unchanged. This is a drain, not a full bill or signed failed debt, and preserves the natural account carrier.

**INFERENCE from executed models.** The table counts changed rows, not distinct numerals. “Digits” compares return bytes only when both models return. “Status” compares `return` vs `fuel.insufficient`. “Full” includes both plus the failure event, site, all invoice fields, failed debit and final accounting. Counting absence of a returned value as an observable gives the union of digits and status: 316 differing cells covering 11 changes. The debit on a refusing event is invisible to both narrow projections.

| Change | Digits | Status | Full | First full witness in descriptor order |
|---|---:|---:|---:|---:|
| M01 low-30 sum | 18 | 0 | 18 | `limbs.1.carry.exact` |
| M02 low-60 product | 14 | 0 | 14 | `limbs.2.neighbours.exact` |
| M03 absolute subtraction | 8 | 0 | 8 | `small.sub.0.1.exact` |
| M04 reversed subtraction | 21 | 0 | 21 | `small.sub.0.1.exact` |
| M05 zero width for zero | 0 | 15 | 30 | `small.add.0.0.exact` |
| M06 smaller add work | 0 | 13 | 26 | `small.add.2.5.exact` |
| M07 no extra add reservation | 0 | 23 | 46 | `small.add.0.0.exact` |
| M08 right width for sub reservation | 0 | 19 | 38 | `small.sub.2.5.exact` |
| M09 sum for product work | 0 | 27 | 54 | `small.mul.0.0.exact` |
| M10 one-unit overdraft | 0 | 79 | 79 | `small.add.0.0.one-less` |
| M11 strict affordability | 0 | 79 | 79 | `small.add.0.0.exact` |
| M12 debit at shortfall | 0 | 0 | 79 | `small.add.0.0.one-less` |
| **Differing cells** | **61** | **255** | **492** | 1,896 comparisons |

In the matrix, `-` is no full difference; `R:` means different digits with both returning; `S:` means different status; `A:` means account/stop fields only (176 such cells). The suffix is the first differing terminal field, ordered status, result digits, failure event/site, invoice A/R/T/W/total, failed debit, budget, used, remaining. This is a defined comparison order, not a serialization claim. The sidecar also gives the first differing model event attempt and all differing terminal fields. An unchanged success does not make that run's paid quote a public observation; baseline attempt traces are diagnostics.

No mutant had exactly one witnessing row in any projection. On full records **seven rows witness only M11**: `small.sub.1.1.exact` and `limbs.{1,2,5,16,64,113}.equal.exact`. No full singleton row occurs at one-less funding: every such row detects both M10 and M12. In the digits projection there are 18 M01-only rows, 14 M02-only rows and 13 M04-only rows. In the status projection there are 15 M10-only rows and 62 M11-only rows. `SUMMARY.json` lists every singleton and per-projection first witness, and the row matrix allows lookup of all others.

### Small checks and wide controls

**INFERENCE.** Two arithmetical desk checks, derived separately from the event code, agreed with the executable records and locations:

| Source operands | Exact return / used / remaining | One-less failed invoice / used / remaining |
|---|---|---|
| `small.sub.2.5`: 2, 5 | `0` / 13 / 0 | `(5,2,0,3;10)` / 3 / 9 |
| `word.63.product`: $2^{63}+1,2^{63}-1$ | `85070591730234615865843651857942052863` / 4289 / 0 | `(127,127,0,4032;4286)` / 3 / 4285 |

Both one-less rows fail at (0, [], 12) with zero debit. On `small.sub.2.5.exact`, M03 and M04 return `3`; M08 instead raises the quote to 11 and refuses. `small.sub.1.0.exact` separates the two changed subtraction values: M03 leaves `1`, M04 gives `0`. On `small.mul.0.0.exact`, M05 charges zero at arithmetic instead of 5, but still returns `0`; M09 raises the arithmetic cost to 6 and refuses. `limbs.1.carry.exact` separates the sum outputs at `1073741824` versus `0` for M01. The desk analysis also predicted all three per-mutation count vectors and which group can be omitted, and those predictions agreed with the run.

The synthetic grid includes a same-total comparison control. In `sub(2,2)` versus `sub(1,7)` with one-less funding, the baseline stop is at the same site with budget 10, used 3, remaining 7 and total invoice 8, but invoices `(4,2,0,2)` and `(4,1,0,3)` differ. This is a pair of different starts, not a thirteenth mutation. No specified single change produces a component-only, same-total quote change on a fixed start: M05 moves affected entries only down and M06–M09 each replace one component. A comparator that checks only totals still misses the exhibited inter-start distinction.

## Group deletion and survivors

All eight subsets were rerun directly with frozen starts (632 baseline and 7,584 mutant recomputations). The directly detected sets were then compared with per-group unions. Here S = zero, one and floor; L = radix $2^{30}$ boundaries; W = beyond-word product.

| Retained | Baseline rows | Digits changes | Status changes | Full changes | Full losses |
|---|---:|---:|---:|---:|---|
| none | 0 | 0 | 0 | 0 | M01–M12 |
| S | 30 | 2 | 7 | 10 | M01, M02 |
| L | 120 | 4 | 7 | 12 | none |
| W | 8 | 1 | 3 | 5 | M01, M03–M08 |
| S + L | 150 | 4 | 7 | 12 | none |
| S + W | 38 | 3 | 7 | 11 | M01 |
| L + W | 128 | 4 | 7 | 12 | none |
| S + L + W | 158 | 4 | 7 | 12 | none |

**INFERENCE.** S and W can be removed individually or together without losing a distinction in this test. Do not infer they are generally redundant: W gives independently readable wide products, and S contains the cheapest controls. There are no full-record survivors. Result-only survivors are M05–M12. Status-only survivors are M01–M04 and M12.

**CAPPED at the stated ceiling; finite grid exhausted.** For the remaining narrow-projection questions, all ordered pairs from `0,1,2,3,7,8,1073741823,1073741824` were tested for each of the three operations and both budgets: 384 baseline rows, 4,608 mutant runs, another 192 exact decimal-column checks. No narrower projection gained a detection. The grid was not run as a larger search for full-record survivors, because there were none. In this model, tariffs/payments can alter status but not digits on two successful runs, and output-only changes or a refusing debit can leave status invariant. Bounded non-detection does not establish equivalence as a compiler property.

## Replay and limits

- `PAIRS.json` is the bound data join with preserved original starts and both frozen budgets. `PREDICTIONS.md` and `PREDICTED.jsonl` predate the interpreter; the clocked pre-run hashes are in `RUN_LOG.txt`.
- `MATRIX.csv` contains exactly 158 rows and 12 change columns plus the ID key. `DETECTIONS.jsonl` explains its 492 positive cells. `BASELINES.jsonl` gives the observed terminal record and attempted events; `SUMMARY.json` gives counts, complete witness lists and subset decisions; `GRID_FIXTURES.jsonl` contains the supplemental synthetic starts and records.
- `CHECK.py` uses only Python's standard library; no repo code is imported or executed. Re-run the two logged commands from a writable packet copy, substituting the path to the same digest-checked public descriptor file. The two commands are serial. The check enforces a 1 GiB address-space limit, 16,384 bits per integer, 5,000 digits and eight attempts per run; the baseline corpus reached 3,391 operand bits, 6,780 result bits, 2,041 result digits and five attempts. It made 711 baseline event attempts and 8,595 mutated event attempts in the primary matrix.
- `VERIFY_PACKET.py --sealed` is a read-only check of the seal, matrix/sidecar and baseline/prediction joins, desk counts, singleton counts, subset unions and complete grid. It does not import the evaluator model.
- **NOT RUN:** compiler, native or reference binaries; existing executable fixture or whole-suite replay; serialization/capture comparison; reviewer work; price adoption, installation and release verification. The model is limited to the selected source shape and tariff premise. Neither wrong kinds, arbitrary callers/fuel, host limits nor a changed pinned program was tested.

**PROPOSED next test.** Keep a compact replay with a radix carry, a beyond-word product and the original exact/one-less shortfall pair. On any later independent approved native replay, compare the whole failed invoice and debit, not merely status or invoice total. Keep the proof boundary explicit before treating this author packet as native evidence.
