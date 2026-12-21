**PASS — bounded author evidence for the provisional Milestone B tuple invoice.** Predictions and a separate serial model agree on all 156 quotes and 468 fresh payment trials. No compiler, evaluator, or store was executed. This is not price adoption, installation, or independent review.

## Premise and source trace

**SOURCE.** At public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`, the five allowed file digests match the bytes of their pinned blobs. See [INPUT_BINDINGS.json](INPUT_BINDINGS.json) and [SOURCE-LOG.txt](SOURCE-LOG.txt). `compiler/METER.md:3,7–9,22,24,26` identifies the table as provisional; the tuple row applies to *already obtained* fields and does not price evaluating the fields. It charges before canonical lookup or construction, including for the empty tuple. Canonical reuse or sharing does not change the selected charge.

**SOURCE.** This is a single exact-natural fuel meter. The invoice splits it into argument parts `A`, prospective result reservation `R`, temporary semantic parts `T`, and work `W`. In this report `C` denotes their scalar sum, not a separate construction balance. Nothing here measures physical allocation.

| Step | Pinned clause | How it determines this invoice |
|---|---|---|
| Input carrier | `compiler/src/value.mli:1–14,29–33`; `compiler/METER.md:7,22` | Use same-scope immutable values. A position containing builtin none is a stored value, not an absent position. The tuple interface preserves ordered fields. |
| `part` | `compiler/src/meter.ml:88–90`; `compiler/src/natural.mli:1–3,26–29`; `compiler/METER.md:7` | `Some nat` contributes `max(1,bit_length(nat))`; a tuple or builtin none contributes one. The underlying exact bit length of zero is zero; the minimum of one is the meter rule. |
| `tuple` | `compiler/src/meter.ml:99–104` | Fold over supplied positions from zero width and zero sum. Add one to width and the field's part to the sum at every position. No traversal of nested tuple fields and no memoization by node identity in this fold. |
| `price` | `compiler/src/meter.ml:28–45,47–57,64–79`; `compiler/METER.md:9,22` | `Tuple` selects `Tuple_row`. `Field_sum` gives `A=s`; `Width_plus_one` gives `R=n+1`; `Zero,Zero` give `T=W=0`. The result is `Known` with full invoice and the event. `compiler/src/meter.mli:10–12,32–35` exposes that exact quote without building a Loom result. |
| `pay` | `compiler/src/meter.ml:109–119,121–148`; `compiler/src/meter.mli:14–23,27–30,42–44`; `compiler/METER.md:30,32,38–42` | A fresh meter has budget `B`, used 0 and remaining `B`. If `B<C`, latch an insufficient stop with original accounting, failed tuple, caller location and the full invoice, debit zero, and do not call the callback. Otherwise commit the debit before calling the callback once. Exact natural comparison, addition and subtraction are specified in `compiler/src/natural.mli:15–21`. |

## Predictions and observed census

**INFERENCE, predicted before checking.** The synthetic alphabet in order is `[0,H,none,E,D]`, with `H=2^60`, `E=()`, and `D=(H,H,E)`. The two H positions inside D point to the same obtained H; each repeated top-level ID also reuses its one obtained node. Do not evaluate any of the children. Form every ordered list of length 0 through 3, with repetition. The count is `1+5+25+125=156`. Let `n` count positions and `h` count H at those positions. H has mathematical bit length 61; each of the other four symbols contributes one. Therefore:

```text
A = (n-h) + 61h = n+60h
R = n+1
T = W = 0
C = 1+2n+60h
```

**INFERENCE, checked.** These are the observed bins. Each bin has `choose(n,h) × 4^(n-h)` ordered lists.

| n | h | Lists | A | R | T | W | C |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 1 | 0 | 1 | 0 | 0 | 1 |
| 1 | 0 | 4 | 1 | 2 | 0 | 0 | 3 |
| 1 | 1 | 1 | 61 | 2 | 0 | 0 | 63 |
| 2 | 0 | 16 | 2 | 3 | 0 | 0 | 5 |
| 2 | 1 | 8 | 62 | 3 | 0 | 0 | 65 |
| 2 | 2 | 1 | 122 | 3 | 0 | 0 | 125 |
| 3 | 0 | 64 | 3 | 4 | 0 | 0 | 7 |
| 3 | 1 | 48 | 63 | 4 | 0 | 0 | 67 |
| 3 | 2 | 12 | 123 | 4 | 0 | 0 | 127 |
| 3 | 3 | 1 | 183 | 4 | 0 | 0 | 187 |

**INFERENCE, checked.** Price matches its reversed list in all 156 directed comparisons (36 fixed lists, 60 distinct nontrivial pairs). This says nothing about equality of the ordered tuple values. Fourteen lists contain D at least twice. In particular `[D,D]` costs 5 with components `(2,3,0,0)`; the repeated D occupies two positions and neither copy opens its fields. `[none]` costs 3 versus 1 for `[]`.

**INFERENCE, no separating pair in this corpus.** Suppose two lists have equal total. Then `2(n-n') = 60(h'-h)`. The left side has magnitude at most 6, so the right side, a multiple of 60, is zero. Thus `n=n'` and `h=h'`, forcing all four components to agree. The 10 bins have 10 different totals. Matching the total here consequently cannot expose a redistribution of components between two valid fixture quotes; the comparisons still check A, R, T, and W independently.

## Payment trials

For each predicted `C`, use three independent meters and one request on each. The counting callback records the invoice and accounting at entry and returns a fixed sentinel; it does not touch a store. Synthetic `s001`–`s156` labels are passed as caller locations. The expectations below were frozen before the fold ran.

| Fresh budget | Result | Callback count | Used | Remaining | Failure record |
|---:|---|---:|---:|---:|---|
| `C-1` | Error | 0 | 0 | `C-1` | `fuel.insufficient`, entire quote, event Tuple, synthetic location, accounting unchanged, failed-operation debit 0 |
| `C` | Ok | 1 | `C` | 0 | None |
| `C+1` | Ok | 1 | `C` | 1 | None |

**INFERENCE, checked.** All 468 observations agree with the frozen expectations, including 156 fully populated stops and 312 paid callbacks with the post-debit accounting already visible. All 468 satisfy `used + remaining = initial budget`. No short trial debited or called the callback. The model returned the callback sentinel in all 312 successes. The paid and failed results do not infer any construction cost from canonical hits.

## Smallest separating lists

**INFERENCE.** The table varies one pricing rule at a time, holding the requested tuple fixed. Both tuple-price columns show `(A,R,T,W; total)`. The budget column gives the smaller of the two totals: that quote is payable while the larger is not. These are quote controls, not additional payment trials.

| Changed rule | Shortest list | Pinned price | Changed price | Separating budget | Different quotes in census |
|---|---|---|---|---:|---:|
| Bill each equal field only once in A | `[0,0]` | `(2,3,0,0;5)` | `(1,3,0,0;4)` | 4 | 70 |
| Flatten D one level in A, keeping the result's arity | `[D]` | `(1,2,0,0;3)` | `(123,2,0,0;125)` | 3 | 71 |
| Price the natural zero at zero | `[0]` | `(1,2,0,0;3)` | `(0,2,0,0;2)` | 2 | 71 |
| Drop the header from R | `[]` | `(0,1,0,0;1)` | `(0,0,0,0;0)` | 0 | 156 |
| Make just the empty tuple free | `[]` | `(0,1,0,0;1)` | `(0,0,0,0;0)` | 0 | 1 |

The first change requires two positions; the second and third require a D and a natural zero respectively; the other two already change the empty list. On `[0]` dropping the header costs 2 whereas making just the empty tuple free leaves the cost 3. For the flattening control, the wrong argument sum is `61+61+1=123` from D's immediate children; it does not rewrite the tuple result. An actual splice replacing the outer D position by those three children would also change R (to 4). Either meaning separates on `[D]`; only the invoice-only mutation was run. Across all five quote mutations, 780 comparisons were made after the original corpus, with no added payment requests.

## Replay and limits

**SOURCE for author evidence.** [FIXTURES.json](FIXTURES.json) fixes the immutable graph and enumeration. [predict.py](predict.py) generated [PREDICTIONS.json](PREDICTIONS.json) with the closed form and 468 threshold expectations before [check.py](check.py) ran. The checker separately enumerated ordered products, folded the positions using Python's mathematical bit lengths, and modeled payment with a fresh serial balance and one counting callback. It compared full records and wrote [TUPLES.json](TUPLES.json) (156 quote rows and 468 payment comparison rows keyed by site and offset). [audit_bytes.py](audit_bytes.py) reread the serialized output without importing either script, checked the histogram, invoice and three thresholds per site, and rejected duplicate JSON keys. It is a second author check, not a separate review. The UTC logs contain outputs, commands, and the recorded tool versions.

From this delivery directory, replay the steps in sequence:

```sh
timeout --foreground 30s prlimit --as=1073741824 -- python3 -I -B predict.py
grep -E '^[a-f0-9]{64}  (FIXTURES|PREDICTIONS)\.json$' PREDICTIONS-LOG.txt | sha256sum -c -
timeout --foreground 30s prlimit --as=1073741824 -- python3 -I -B check.py
timeout --foreground 30s prlimit --as=1073741824 -- python3 -I -B audit_bytes.py
```

The Python runs used only the standard library, one at a time, with a 1 GiB soft and hard address-space ceiling and 30-second wall limit. No check was CAPPED. The fixed census is exhaustive only over its stated carrier and arities. The source trace follows only five public files; the source's links and other files were not followed. **NOT RUN:** repository code, native compiler or evaluator, actual tuple lookup/construction, exceptions, contended commits, requests after a stop, whole-run accounting, and independent review. No approval, installation or open-item closure is asserted.

**PROPOSED, not run.** If a later review wants a positive same-total/different-components control, extend the arity bound specifically for `[H]` versus a list of 31 obtained one-part positions. The formula predicts both at 63, but their `(A,R)` pairs would be `(61,2)` and `(31,32)`.
