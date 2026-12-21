# 0122 · Unary call resumption under the provisional B meter

**Verdict: SEALED as bounded source-derived and synthetic author evidence.** The pinned source predicts that the pending tuple frame restores the caller's owner and argument, and that both exact-budget executions return at zero remaining fuel. Two differently structured Python models agree for every selected budget: **A uses 41 fuel, B uses 26**. This is not a Loom execution, independent reviewer verdict, adoption of the tariff, installation, or general evaluator-correctness claim.

## Scope and exact input

**SOURCE.** The eight public blobs in `INPUT_BINDINGS.json` were verified at `928720a550f0a51cc93b88a417163b16562f5a94`. For the technical review, paths cited from inside the blobs were opaque labels, not opened. `compiler/EVALUATOR.md:3,7–13` describes the provisional spelling and admitted machine. `compiler/src/checker.mli:1–16,47–58` exposes the checked forms and whole-program admission boundary. `compiler/src/eval.mli:15–26` requires the same value store as the reader and a fresh meter. No construct from the primitive or M2 pricing rows is used.

**INFERENCE / premise.** Start *after* admission with the supplied table, `main→0`, `f→1`, `main` selected as entry. Each definition has one local slot 0 (`x` or `y`); the `f` references target definition 1; `tuple` has its constructor role; literal 2 or 0 is an already prepared natural in the same store. Assume the admitted spans start at the zero-based byte positions below. In B the outer call is given the inner tuple as its one bound value: evaluator form `Call of int * expression` and `enter` do not require that runtime argument to be a natural. Only the external input is supplied as a natural. These are assumptions about admitted data, not a reader/checker result. No acceptance of other syntax or sorts is inferred.

**A**, input `7`, 59 bytes (each displayed declaration ends in LF):

```text
def main[x]=tuple[f[2],x,f[x]]
def f[y]=tuple[y,tuple[],y]
```

```text
64 65 66 20 6d 61 69 6e 5b 78 5d 3d 74 75 70 6c
65 5b 66 5b 32 5d 2c 78 2c 66 5b 78 5d 5d 0a 64
65 66 20 66 5b 79 5d 3d 74 75 70 6c 65 5b 79 2c
74 75 70 6c 65 5b 5d 2c 79 5d 0a
```

**B**, input `2`, 49 bytes (each displayed declaration ends in LF):

```text
def main[x]=tuple[f[f[x]],x]
def f[y]=tuple[y,0]
```

```text
64 65 66 20 6d 61 69 6e 5b 78 5d 3d 74 75 70 6c
65 5b 66 5b 66 5b 78 5d 5d 2c 78 5d 0a 64 65 66
20 66 5b 79 5d 3d 74 75 70 6c 65 5b 79 2c 30 5d
0a
```

**INFERENCE.** The notation is `definition:path@byte`. These indexed bodies, their re-created bytes and the literal fixtures are all supplied; the test renders manually supplied checked-expression stand-ins back to their fixture bytes. It does not parse a Loom program.

| Case | Definition | Indexed body |
|---|---|---|
| A | 0 main | `[]@12 Tuple([0]@18 Call(1,[0,0]@20 Literal(2)), [1]@23 Local(0), [2]@25 Call(1,[2,0]@27 Local(0)))` |
| A | 1 f | `[]@40 Tuple([0]@46 Local(0), [1]@48 Tuple(), [2]@56 Local(0))` |
| B | 0 main | `[]@12 Tuple([0]@18 Call(1,[0,0]@20 Call(1,[0,0,0]@22 Local(0))), [1]@26 Local(0))` |
| B | 1 f | `[]@38 Tuple([0]@44 Local(0), [1]@46 Literal(0))` |

## Which state actually resumes

**SOURCE.** In `compiler/src/eval.ml:12–19`, activation is `(owner, argument)`; a return frame stores a location, a pending call stores `(location, target)`, and a tuple frame saves activation, parent location, the next field index, remaining fields and reverse obtained values. Lines 25–32 and 42–49 form a fresh body root in its definition; 50–67 visit a call's argument child 0 first. Lines 68–87 advance tuple fields and deliver a body result. `eval.ml:94–100` obtains the natural input outside Entry payment, establishes `0:-@-`, then calls the entry-attempt hook and pays Entry before body entry. Neither the hook nor input preparation is a metered event. `0:-@-` is **not** the main body location `0:[]@12`. `eval.ml:1–5` and `eval.mli:2–6` distinguish the absent path from the present empty path.

**INFERENCE.** The following are named states, not additional charged events. Tuple notation `()` is the empty ordered tuple. All frames outlive only the waiting computation in this model.

| Transition | Saved or restored state |
|---|---|
| A, `f[2]` argument finished | Deliver 2 to `Call_argument(0:[0]@18, 1)`. Pay at that caller site; enter f with `(owner=1,arg=2)`. Main's pending tuple frame is `(owner=0,arg=7, at=0:[]@12, next=1, rest=[x,f[x]], reversal=[])`. |
| A, first f return | `Return_body(1:[]@40)` meters a free return. Append to the reverse accumulator by prepending `(2,(),2)`. Restore the saved main activation `(0,7)` and visit field 1 at `0:[1]@23`; it yields 7, not 2. |
| A, field 2 entered | Pending main frame has `next=3, rest=[]` and reverse accumulator `[7,(2,(),2)]`. Field-2 argument is fetched at `0:[2,0]@27` under the original main activation. Its call pays at `0:[2]@25` and starts f with `(1,7)`. |
| A, second f return | After the second free f return, main's saved frame receives `(7,(),7)`. Reverse values are `[(7,(),7),7,(2,(),2)]`. After the root tuple pays, reversal restores written order; main's free return completes. |
| B, inner call entered | In main, evaluate the inner argument at `0:[0,0,0]@22`; pay the inner call at `0:[0,0]@20`; f enters with `(1,2)`. Below its return frame sits the pending **outer** `Call_argument(0:[0]@18,1)`, then main's tuple frame `(0,2,0:[]@12,next=1,rest=[x],reversal=[])`. |
| B, inner f return | Return `(2,0)` to that outer call frame, not to the main tuple frame. The outer call pays at `0:[0]@18` and enters f with `(1,(2,0))`. No caller activation is needed in the `Call_argument` frame for this step. |
| B, outer f return | The next pending frame is now main's tuple frame. Restore `(0,2)` and visit `x` at `0:[1]@26` after recording `((2,0),0)`. After x, reverse values are `[2,((2,0),0)]`; the paid root callback reverses them to written order. |

In each f activation, a tuple-field frame for f similarly saves f's own owner and that activation's argument. The return location does not itself restore a binder; the receiving tuple frame does. The nested B calls are two written sites, not siblings. A's two calls are two siblings; its two visits to each f body location start new activations even though the locations are equal.

## Invoice, event and budget ledgers

**SOURCE.** `compiler/METER.md:3,7–24,28–40` and `compiler/src/meter.ml:32–44,64–81,88–104` give the provisional single-balance B price. Invoice columns are argument parts **A**, result reservation **R**, temporary parts **T**, and work **W**; total is their sum, not a paired-resource vector. Entry, literal, variable and unary call each cost `(0,0,0,1)`; Return costs `(0,0,0,0)`. For k obtained tuple fields, `(sum(part),k+1,0,0)`, counting every field position. Natural `part(n)=max(1,bit_length(n))`, so 0 costs one part, 2 costs two and 7 costs three; a tuple operand contributes 1 independently of width, contents or sharing. The meter's tuple fold sees reverse obtained order, which preserves both the width and sum. `eval.ml:68–77` builds the ordered array and calls the store *inside* the paid callback. `meter.ml:109–119,121–148` starts at used 0, treats `remaining < total` as insufficient, latches the stop with zero failed-operation debit, and commits a positive payment before building. With cost 0, the paid continuation still runs even with 0 remaining. `meter.mli:32–44` separates quoting and the paid build.

**INFERENCE.** Complete ordered event ledgers follow. “After” is cumulative fuel used; the debit for a covered event is the sum of its tuple of four numbers. Value column shows a yielded value, paid call's argument, or returned result. Input natural preparation precedes event 1 for every budget, including 0. `E01` is the entry attempt and charge at `0:-@-`, not a charge at the body root.

### A · input 7 · total 41

| # | Event | Site | (A,R,T,W) | After | Value or argument |
|---:|---|---|---|---:|---|
| 1 | Entry | `0:-@-` | 0,0,0,1 | 1 | preobtained 7 becomes main's bound input |
| 2 | Literal | `0:[0,0]@20` | 0,0,0,1 | 2 | 2 |
| 3 | Call | `0:[0]@18` | 0,0,0,1 | 3 | f(2) |
| 4 | Variable | `1:[0]@46` | 0,0,0,1 | 4 | 2 |
| 5 | Tuple | `1:[1]@48` | 0,1,0,0 | 5 | `()` |
| 6 | Variable | `1:[2]@56` | 0,0,0,1 | 6 | 2 |
| 7 | Tuple | `1:[]@40` | 5,4,0,0 | 15 | `(2,(),2)` |
| 8 | Return | `1:[]@40` | 0,0,0,0 | 15 | `(2,(),2)` |
| 9 | Variable | `0:[1]@23` | 0,0,0,1 | 16 | 7 |
| 10 | Variable | `0:[2,0]@27` | 0,0,0,1 | 17 | 7 |
| 11 | Call | `0:[2]@25` | 0,0,0,1 | 18 | f(7) |
| 12 | Variable | `1:[0]@46` | 0,0,0,1 | 19 | 7 |
| 13 | Tuple | `1:[1]@48` | 0,1,0,0 | 20 | `()`, evaluated and paid again |
| 14 | Variable | `1:[2]@56` | 0,0,0,1 | 21 | 7 |
| 15 | Tuple | `1:[]@40` | 7,4,0,0 | 32 | `(7,(),7)` |
| 16 | Return | `1:[]@40` | 0,0,0,0 | 32 | `(7,(),7)` |
| 17 | Tuple | `0:[]@12` | 5,4,0,0 | 41 | `((2,(),2),7,(7,(),7))` |
| 18 | Return | `0:[]@12` | 0,0,0,0 | 41 | `((2,(),2),7,(7,(),7))` |

### B · input 2 · total 26

| # | Event | Site | (A,R,T,W) | After | Value or argument |
|---:|---|---|---|---:|---|
| 1 | Entry | `0:-@-` | 0,0,0,1 | 1 | preobtained 2 becomes main's bound input |
| 2 | Variable | `0:[0,0,0]@22` | 0,0,0,1 | 2 | 2 |
| 3 | Call | `0:[0,0]@20` | 0,0,0,1 | 3 | f(2) |
| 4 | Variable | `1:[0]@44` | 0,0,0,1 | 4 | 2 |
| 5 | Literal | `1:[1]@46` | 0,0,0,1 | 5 | 0 |
| 6 | Tuple | `1:[]@38` | 3,3,0,0 | 11 | `(2,0)` |
| 7 | Return | `1:[]@38` | 0,0,0,0 | 11 | `(2,0)` |
| 8 | Call | `0:[0]@18` | 0,0,0,1 | 12 | f((2,0)) |
| 9 | Variable | `1:[0]@44` | 0,0,0,1 | 13 | `(2,0)` |
| 10 | Literal | `1:[1]@46` | 0,0,0,1 | 14 | 0 |
| 11 | Tuple | `1:[]@38` | 2,3,0,0 | 19 | `((2,0),0)` |
| 12 | Return | `1:[]@38` | 0,0,0,0 | 19 | `((2,0),0)` |
| 13 | Variable | `0:[1]@26` | 0,0,0,1 | 20 | 2 |
| 14 | Tuple | `0:[]@12` | 3,3,0,0 | 26 | `(((2,0),0),2)` |
| 15 | Return | `0:[]@12` | 0,0,0,0 | 26 | `(((2,0),0),2)` |

Per-budget `RESUME.json` rows give the budget, exact used and remaining, explicit paid ordinals (including zero-cost returns), first failed operation and full invoice/location with zero failed debit, tuple callbacks and result. For compact review, this grid lists the first failed ordinal and **used** for each budget band. Paid prefix is every earlier ordinal. `remaining = budget − used`. A successful tuple event always contributes exactly one callback; its log snapshot is the event's “After” balance and `budget − After`. Successful runs include all zero-cost returns.

| A budget | First failed # | Used | B budget | First failed # | Used |
|---|---:|---:|---|---:|---:|
| 0 | 1 | 0 | 0 | 1 | 0 |
| 1 | 2 | 1 | 1 | 2 | 1 |
| 2 | 3 | 2 | 2 | 3 | 2 |
| 3 | 4 | 3 | 3 | 4 | 3 |
| 4 | 5 | 4 | 4 | 5 | 4 |
| 5 | 6 | 5 | 5–10 | 6 | 5 |
| 6–14 | 7 | 6 | 11 | 8 | 11 |
| 15 | 9 | 15 | 12 | 9 | 12 |
| 16 | 10 | 16 | 13 | 10 | 13 |
| 17 | 11 | 17 | 14–18 | 11 | 14 |
| 18 | 12 | 18 | 19 | 13 | 19 |
| 19 | 13 | 19 | 20–25 | 14 | 20 |
| 20 | 14 | 20 | 26–27 | returned | 26 |
| 21–31 | 15 | 21 | | | |
| 32–40 | 17 | 32 | | | |
| 41–42 | returned | 41 | | | |

**Separating checks.** Budget A17 fails the second call at `0:[2]@25`, not the already paid first call; B11 pays the inner return at zero and refuses the outer call at `0:[0]@18`. A40 refuses the main tuple with used 32, remaining 8 and quote `(5,4,0,0; total 9)`; B25 refuses the main tuple with used 20, remaining 5 and quote `(3,3,0,0; total 6)`. Neither constructs the failed result. A41 and B26 return at zero remaining. Intermediate returns do not stop at zero either (A15, A32, B11, B19). The first empty tuple of A remains reachable within the first callee result in main's saved values when the second empty tuple is reached. In the documented canonical model this permits storage reuse, not the removal of either evaluation, payment or callback. The two equal y fields in each A f tuple also remain two reads and two invoice positions.

## Observation boundary and variant discrimination

**SOURCE.** `compiler/src/eval_probe.ml:6–19,23–48` formats balance/location/events and traverses actual tuple fields in written order for its value text. Lines 52–61 describe a stop and check that the exact latched stop was propagated. Lines 63–86 wrap the tuple store: after argument evaluation, at each wrapper invocation it reads the meter's used/remaining, calls `Raw.tuple`, observes the raw interned-count delta, then logs the result. `Raw.natural input` at line 80 prepares the probe's separate preload argument even in mode `none`; `Eval.run`'s own call to `Store.natural` at `eval.ml:94` is the prepared input from the admitted-evaluator boundary analyzed here. Lines 92–113 invoke the reader/checker/evaluator in the actual native probe; 115–136 emit status, detail/value, failed site, invoice, failed debit, balance, callback log and cleanup field.

**INFERENCE.** Normal structural mode does not emit identities for paid event sites, an all-event ledger, intermediate arguments, stack frames, caller restorations, callback source locations, or input/entry-hook receipts. The probe's tuple log can distinguish callback count and payment time even when stored content is reused, but it cannot alone certify where a successful callback originated. The test compares a normalized projection of supported fields: structural value trees, not actual `Value.local_header` bytes, and not a guessed `Raw.interned_count` delta. The model's “logical repeat” flag is derived by value and is not a runtime allocation observation. Native formatting/allocation, cleanup weak-reference behavior, runtime effects of stops, reader admission, checker admission, and primitive execution are all **NOT RUN**. Modeling no preload avoids assuming any extra stores.

**PROPOSED test variants, not findings about pinned implementation.** The minima below are exhaustive across the requested baseline grids only. In “derived” the first attempted event's in-scope semantic operand can differ even if payment is refused, but internal frame annotations by themselves are not compared. Example: A15 knows the wrong bound operand for the now-reached caller variable, but it has not yielded; its projected stop is unchanged. “Probe” means the normalized normal structural projection defined above. “None” means no distinction over the selected case/grid, not a universal equivalence.

| Variant | A derived / probe | B derived / probe | Small distinguishing case or reason |
|---|---|---|---|
| Restore the callee argument | 15 / 21 | 19 / 20 | A's next checked read has 2 instead of 7; first public difference is f's second root bill 9 instead of 11. B restores `(2,0)` instead of 2, so the main quote becomes 5 instead of 6. |
| Retain the callee definition index | 15 / 15 | 19 / 19 | Refused sibling read becomes `1:[1]@23` or `1:[1]@26` rather than definition 0. Cached tuple-root site is not rewritten. |
| Reverse stored fields, not visitation | 41 / 41 | 11 / 11 | A's f values are palindromes; the main tuple is not. B's first callback becomes `(0,2)` instead of `(2,0)`. |
| Use one call-payment path for both A sibling calls | 17 / 17 | None / None | A changes `0:[2]@25` to `0:[0]@25` only, retaining the byte and child path. B's two calls are nested, not siblings. |
| Skip repeated construction and bill | 19 / 19 | None / None | A should refuse the second empty tuple at `1:[1]@48`; the mutant skips it and refuses the following y at `1:[2]@56`. B has no repeat. |
| Skip repeat callback but keep its bill | 20 / 20 | None / None | A pays the empty tuple with the same used and stop, but the third callback is missing. B has no repeat. |
| Build before payment | 4 / 4 | 5 / 5 | Callback appears on the first failed tuple, with used 4 or 5 before its debit. The failed invoice and balance alone still agree. |
| Treat zero remaining as automatic failure | 15 / 15 | 11 / 11 | First free f return is falsely refused against a zero invoice. At A41/B26 would also block the otherwise completed exact-budget result. |
| Substitute the body root for Entry's absent location | 0 / 0 | 0 / 0 | Incorrect `0:[]@12` instead of `0:-@-` on the very first stop. |
| Omit free return events only | 15 / None | 11 / None | The paid-event ledger omits the first Return. Payment, continued delivery, values, stops, callback logs and balances are identical for all 71 projected starts. |
| Deduplicate equal field arguments in the tuple bill | 6 / 6 | None / None | The first A f root's A component becomes 3 rather than 5, despite its two y positions. No equal siblings in B. |
| Recurse inside a tuple operand's part | 32 / 32 | 14 / 14 | A's main quote becomes 19 instead of 9. B's outer f root quote becomes 7 instead of 5. |
| Drop the callee's obtained value from the main tuple prefix | 32 / 32 | 20 / 20 | A's main quote becomes 5 instead of 9 when it retains only x; B's main quote becomes 4 instead of 6. |

The private trace would be necessary to detect the omitted accounting-free return as an event. A proposed future conformance boundary is a small, source-site-tied successful-return witness, if retention of that event is to be claimed; the normal probe would not establish it. No such instrumentation was introduced.

## Reproduction, counts and limitations

**INFERENCE / executed author checks.** Freeze the manually derived event/balance tables and mutation minima in `PREDICTIONS.json` before running. The recursive model substitutes a value for the one local slot while preserving every occurrence's read charge. It computes an unconditional event tape in increasing child positions and selects the maximal affordable ordered prefix using cumulative thresholds. The frame model operates from the indexed stand-ins with an explicit stack of tagged frames, locations and visit/deliver states; it separately quotes and pays each event as reached, applies the constructor only at the selected boundary, and halts immediately on insufficiency. They share fixture and record schema, not control flow, width calculation or frontier selection. A separate private desk derivation and parent check agreed on the handwritten trace totals, milestone balances and result ordering; the desk compare covered the two full event orders, sites and the key variant minima. This is internal author-side validation, not the card's designated independent external review.

**Actual:** 71 comparisons (A 43, B 28), 67 first-stops and four returns; 767 baseline attempts (700 covered, including free returns; 67 insufficient), 130 callback rows across budgets. The two full ledgers contain 33 events and eight callbacks. There are 20 explicit one-short/exact-zero/pre-Entry boundary controls. The 13 variants cover 923 budgeted simulations: 22 of 26 variant-case pairs differ in the derived record and 20 of 26 differ in the probe projection; all 13 variants are distinguished on at least one derived row, 12 on at least one projected row. Largest measured trace count 18, explicit loop steps 29; caps 64 events/trace, 256 budgets/program and 256 loop steps, with 1,073,741,824-byte address-space limit for each serial check. No cap was reached. No repository code, compiler imports, native build, native run, or full suite execution took place.

**Exact commands.** From this delivery folder (POSIX shell; Python standard library only):

```sh
prlimit --as=1073741824:1073741824 -- python3 -B check_resume.py --write   # only if RESUME.json does not already exist
prlimit --as=1073741824:1073741824 -- python3 -B check_resume.py           # replay and compare exact RESUME.json bytes
```

For public seal reproduction only: `prlimit --as=1073741824:1073741824 -- git clone --quiet --no-checkout https://github.com/Gregory-Cross/LoomLang.git public`; verify the commit with `git -C public rev-parse --verify '928720a550f0a51cc93b88a417163b16562f5a94^{commit}'`; extract each listed blob using `prlimit --as=1073741824:1073741824 -- git -C public cat-file blob "928720a550f0a51cc93b88a417163b16562f5a94:$path"`; verify its raw bytes with `sha256sum -c -`. `RUN.log` records UTC times, version output, pre-run seals and actual result. Neither a source lowering nor a compiler change is proposed as an accepted decision. For independent review, hand-substitute the fixture bytes, re-add the invoice rows, and check the above one-short or zero-remaining cuts without depending on our checker.
