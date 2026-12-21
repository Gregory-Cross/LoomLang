# DOT-0126 — strict arithmetic at checked heads

**PASS, bounded author desk evidence.** All **99/99** selected records agree between the handwritten event lists and a separate recursive exact-integer interpreter. There were **24 returns, 75 first-unpaid stops**, and **345 reached quotations** (270 paid). All three deliberately wrong variants were detected. Nothing here is a run of Loom, the compiler, or the native fixture suite. The prices remain provisional.

## Starting premise and scope

**SOURCE.** Public commit `928720a550f0a51cc93b88a417163b16562f5a94`. The seven public file digests match the named inputs; see [INPUT_BINDINGS.json](INPUT_BINDINGS.json) and [PUBLIC-PIN-LOG.txt](PUBLIC-PIN-LOG.txt). Only those public files informed the technical reading. Filenames they refer to were not followed.

**SOURCE.** `compiler/src/checker.mli:1–9` names the resolved `Add | Sub | Mul` tags and the checked forms `Arithmetic(tag,left,right)`, `Tuple(fields)`, and `Literal(value)`. `compiler/EVALUATOR.md:9,13,30` explains admitted forms, paths and the primitive dispatch boundary. `compiler/src/eval.ml:3–5,25–32,50–76,88–92` implements zero-based child indices and reports the expression span's starting byte offset; body root is `[]` (`42–49`).

**INFERENCE.** Start with a resolved `Arithmetic` at definition 0, path `[]`, with fresh scalar fuel **B at that head**, before visiting its children. The 12 synthetic checked trees are in [FIXTURES.json](FIXTURES.json). `()` is notation for `Tuple []`, not a parser assertion; `0,1,7,8` denote already obtained literal values from the natural carrier. Fixture offsets are the specified byte indices in the displayed ASCII mathematical notation, not offsets observed from a reader. The end of the window is delivery of the root's value, or the first unpaid effect. Entry and the enclosing zero-invoice `Return_body` (`eval.ml:80–82,94–100`; `meter.ml:34–39`) are outside the window. The model does not infer Loom sort rules, admitted source syntax or source-to-checked correspondence from these fixtures.

The four ordered children for each root tag are:

| Suffix | Left at `[0]` | Right at `[1]` |
|---|---|---|
| TL | `Tuple []` | `Arithmetic(Add, Literal 7, Literal 1)` |
| TR | `Arithmetic(Add, Literal 7, Literal 1)` | `Tuple []` |
| NL | `Arithmetic(Add, Tuple [], Literal 0)` | `Literal 8` |
| NN | `Literal 0` | `Literal 8` |

A nested left and right append 0 and 1 respectively. For example NL's `Tuple []` is at `[0,0]@8`; its `Literal 0` at `[0,1]@11`; its inner Add at `[0]@4`; its outer right literal at `[1]@14`; and its outer arithmetic at `[]@0`.

## Source path from evaluation to the paid value

1. **SOURCE.** A literal pays its structural bill and delivers the checked value. An empty tuple has no field visits; `next_field` quotes it and calls `Store.tuple` only in the paid callback. The arithmetic frame visits its left child first; delivery to `Primitive_left` visits the right child even when the left is a tuple or builtin none. Only `Primitive_right` dispatches with both obtained values, the original head site and meter. A stop aborts the waiting continuation; there is no subsequent sibling evaluation. See `eval.ml:21–23,39–41,50–76,88–92`.
2. **SOURCE.** `With_primitives` installs `Primitives.Make.dispatch` (`eval.ml:103–113`). Dispatch quotes once via `Meter.arithmetic` and invokes `Meter.pay` with a callback (`primitives.ml:6–19`). `Meter.arithmetic` classifies both values and measures both parts (`meter.ml:83–97`); even in the wrong-kind row an obtained natural keeps its full width. The event retains the exact primitive tag. A literal is `(0,0,0,1)`; the empty tuple is `(0,1,0,0)` (`meter.ml:34–45,64–81,99–104`).
3. **SOURCE.** A known quote below or equal to the available balance pays in full; a greater quote stops, preserving the quote, event and site, with zero failed debit and the prior accounting. The callback is reached only after reservation succeeds (`meter.ml:3–21,109–119,121–148`). A paid numeric call runs the arithmetic and calls `Store.natural` once for its final natural; a paid wrong-kind call returns `Store.none` and does not call the numeric builder (`primitives.ml:8–19`). The quoted widths are prospective, not a count of host allocations or of significant bits actually used by a result (`compiler/PRIMITIVES.md:13–26`; `compiler/EVALUATOR.md:17–30`). Arithmetic used by the meter to compute a price is not the primitive's result construction.
4. **INFERENCE.** `NONE` is the ordinary value produced by a **paid** wrong-kind operation; it can flow into the next operation. JSON `null` in `returned` denotes absence of a delivered root value after exhaustion; it is not `NONE`. State observed at a first unpaid quote retains all previous debits. No output here claims source-level or public serialized report coverage, nor a store hit/miss or OCaml allocation observation.

**SOURCE (reviewed provisional table).** If both operands are natural, let `a,b` be their bit widths (zero has width 1), and `m=max(a,b)`. A tuple or builtin none has part 1. Total scalar debit is `A+R+T+W`; in the balance rule below `C` is a cumulative scalar sum, not the construction component or a second account. See `meter.ml:32–45,64–104` and `compiler/PRIMITIVES.md:13–26`.

| Quote | A | R | T | W |
|---|---:|---:|---:|---:|
| Add naturals | a+b | m+1 | 0 | m |
| Sub naturals | a+b | a | 0 | m |
| Mul naturals | a+b | a+b | 0 | a*b |
| Wrong-kind with exact Add, Sub, or Mul tag | part(left)+part(right) | 0 | 0 | 1 |

**INFERENCE.** `add(7,1)` sees widths 3 and 1 and costs `4+4+0+3=11` after paying the two literals; it delivers `N8`, whose width 4 then contributes to the enclosing wrong-kind quote of 6. `add((),0)` sees parts 1 and 1; after paying the empty tuple and literal it pays 3 and returns `NONE` to wait for the outer right literal. Its enclosing wrong-kind quote is still 6 (`1+4+0+0+1` written as the two inspected parts, R, T, W). With operands `0,8` the Add/Sub/Mul head prices are 14/10/14, despite actual results `N8/N0/N0`. No zero, truncation or interner shortcut changes the quote.

## Existing fixture coverage, source inspection only

**SOURCE.** `compiler/primitive_cases.py:9–27` walks explicit child positions and recognizes the primitive arity refusal; `:48–116` defines a strict-order simulator including literal/tuple/call payment, primitive attempt facts (ordered operands, site, components, required/used/remaining and affordability), wrong-kind and numeric outcomes, and entry/return bookkeeping. `:125–153` takes a caller-supplied case list with fixed, exact or one-less funding and prepares a keyed decimal-request plan. `:164–185` checks coverage of decimal result keys and equality of replayed operand requests and order, and writes expected receipts and derivations. `:188–214` compares one keyed expected/actual record per selected ID and rejects missing, duplicate and unexpected IDs. `:217–233` extracts ordered numeric writes.

**INFERENCE.** Those are facilities the pinned file implements, not proof any concrete 0126 fixture/balance was selected elsewhere. The supplied file does not contain the caller's case list; its imports, source subjects, external decimal oracle and native captures were treated as opaque and not opened or run. No claim about parsing, checking, arity enforcement, entry coverage, or a native run follows.

## Finite comparison

**INFERENCE.** Formula 1 is the handwritten [PAPER-TRACES.tsv](PAPER-TRACES.tsv): ordering, inputs, invoice, cumulative cost and paid value for all 54 successful-path events. [paper_prefix.py](paper_prefix.py) uses only those supplied invoices and values; at each selected budget it clips at the first cumulative cost greater than B. It calculates no primitive result or width. For each positive cumulative cost C it selects C−1 and C, plus 0 and total+1, then deduplicates. [PREDICTIONS.jsonl](PREDICTIONS.jsonl) was frozen with its digest in [PAPER-PREDICTION-LOG.txt](PAPER-PREDICTION-LOG.txt) before the recursive interpreter ran.

Formula 2 is [check.py](check.py). It recursively obtains both checked children, computes exact integer widths and prices, updates the balance before the build callback, and derives its own selection keys using one bounded funded calibration per body (4096). It does not read the handwritten traces or derived predictions to produce its actual runs. It then checks complete records and keys, including paths, synthetic offsets, event tags, ordered operands, invoice components and total, debit/no debit, balances before/after, paid result/absence, first unpaid event and final result. [ACTUAL.jsonl](ACTUAL.jsonl) also matched the frozen predictions byte for byte. A second author-side desk derivation cross-checked the per-shape totals and the inner 11- and 3-unit bills. None of these checks is independent reviewer evidence or tests the presumed common source reading itself.

| Shape (all three root tags) | Positive cumulative costs | Selected/B per root tag | Fully paid result |
|---|---|---:|---|
| TL | 1, 2, 3, 14, 20 | 9 | NONE |
| TR | 1, 2, 13, 14, 20 | 9 | NONE |
| NL | 1, 2, 5, 6, 12 | 9 | NONE |
| NN/Add | 1, 2, 16 | 6 | N8 |
| NN/Sub | 1, 2, 12 | 6 | N0 |
| NN/Mul | 1, 2, 16 | 6 | N0 |

The right-child thresholds matter for all three root tags. On the lower side, the parent is unquoted. On the higher side the right child is paid at zero remaining fuel, then the parent is the first unpaid site:

| Shape | B one below right-child completion | B exactly at right-child completion |
|---|---|---|
| TL | 13: inner Add at `[1]@7` requires 11, remaining 10. | 14: inner Add gives N8; outer wrong-kind head requires 6, remaining 0. |
| TR | 13: tuple at `[1]@13` requires 1, remaining 0. | 14: tuple gives T[]; outer wrong-kind head requires 6, remaining 0. |
| NL | 5: inner Add already gave NONE; right literal at `[1]@14` requires 1, remaining 0. | 6: right literal gives N8; outer wrong-kind head requires 6, remaining 0. |
| NN | 1: right literal at `[1]@6` requires 1, remaining 0. | 2: right literal gives N8; outer numeric head requires 14/10/14, remaining 0. |

At NL B=4 the inner wrong-kind Add itself stops, retaining used 2 and remaining 2; at 5 it pays 3 and delivers NONE before the right literal is tried. At 11 the outer operation still owes 6 with 5 left; at 12 it pays and returns NONE.

### Three deliberately wrong controls

**PROPOSED controls, executed only in the toy interpreter.** “Smallest” orders the **selected** rows by increasing initial B, then by fixture order Add/Sub/Mul and TL/TR/NL/NN. These variants intentionally break separate rules; they are not allegations about Loom. Full differences and keys are in [MUTATIONS.json](MUTATIONS.json).

| Mutation and number of differing rows | Smallest differing row: normal → mutated | First different terminal kind or returned value |
|---|---|---|
| Skip right on already obtained non-natural left. Supply an illicit NONE placeholder, retaining the wrong-kind payment. **48/99**. | `add-TL, B=1`: after the tuple debit, unpaid literal at `[1,0]@11` with quote (0,0,0,1) → unpaid wrong-kind/add at `[]@0` with quote (2,0,0,1). Both use 1, with 0 left, and return nothing. | `add-NL, B=11`: normal is short at the outer head, used 6, remaining 5. Mutation returns NONE, used 7, remaining 4. |
| Price each natural as one **only in the wrong-kind quote**, leaving the two-natural branch unmodified. **36/99**. | `add-NL, B=6`: head sees NONE and N8; quote (5,0,0,1) → (2,0,0,1). Both have zero remaining and no result; only the full invoice separates them. | `add-NL, B=11`: normal is short with 5 left. Mutation pays 3, returns NONE, used 9, remaining 2. |
| Return NONE before wrong-kind payment, after both operands, rather than use the paid callback. **45/99**. | `add-NL, B=2`: unpaid wrong-kind/add at `[0]@4` with quote (2,0,0,1) → unpaid outer literal at `[1]@14` with quote (0,0,0,1). Both use 2 with 0 remaining. | `add-NL, B=4`: normal still cannot pay for inner Add; mutation returns NONE, used 3, remaining 1. |

**PROPOSED.** If these become production regressions, compare full first-unpaid sites and invoices as well as returned values. Equal terminal kind and fuel can conceal both the skipped-right and wrong-width faults at their smallest separating rows.

## Reproduction, limits, and standing

Recorded commands, versions and UTC times: [PUBLIC-PIN-LOG.txt](PUBLIC-PIN-LOG.txt), [PAPER-PREDICTION-LOG.txt](PAPER-PREDICTION-LOG.txt), [DESK-CHECK-LOG.txt](DESK-CHECK-LOG.txt). The checks ran serially under Bash 5.2.37 and Python 3.12.16, standard library only, with an address-space ceiling of 1 GiB (`ulimit -v 1048576`), no Python bytecode. The recursive script requires that ceiling. In a fresh reproduction directory copy only `FIXTURES.json PAPER-TRACES.tsv paper_prefix.py check.py`, then run:

```bash
set -euo pipefail
ulimit -v 1048576
export LC_ALL=C
time python3 -B paper_prefix.py
time python3 -B check.py
cmp -s PREDICTIONS.jsonl ACTUAL.jsonl
```

One funded calibration for each of 12 bodies was additional to the 99 matched runs; each of three variants was run on the same 99 selections. Maximum 5 reached events of 32 and 9 selected balances of 68 per body; no cap reached. The desk checker reported peak RSS 10,496 KiB. No listed selection was missing. **NOT RUN:** source checking or reader/entry controls, compiled/native execution, existing whole suites, native/store witnesses, external verification, and independent review. This is author evidence, with no installation, acceptance, adopted prices, owner decision, or open-item closure.

## Tables

In the first tables, each event shows what it **would** deliver if paid. `N0` means natural zero, `T[]` the empty tuple, `NONE` builtin none. All sites have definition index 0; `[path]@offset` records the written child indices and synthetic offset. In the second tables, the debit list contains only paid operations, and an unpaid quote (when present) has debit 0 and returns no value. Remaining and used always sum to B. Full per-attempt balances, including the unpaid attempt and all prior paid values, are in the JSONL.
### add-TL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[1,0]@11` | literal | - | (0,0,0,1) | 1 | 2 | N7 |
| 3 | `[1,1]@13` | literal | - | (0,0,0,1) | 1 | 3 | N1 |
| 4 | `[1]@7` | add | N7, N1 | (4,4,0,3) | 11 | 14 | N8 |
| 5 | `[]@0` | wrong-kind/add | T[], N8 | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[1,0]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[1,1]@13` literal | (0,0,0,1) = 1 | - |
| 3 | 1,1,1 | 3 | 0 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,1 | 3 | 10 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 14 | 1,1,1,11 | 14 | 0 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 19 | 1,1,1,11 | 14 | 5 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 20 | 1,1,1,11,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,1,11,6 | 20 | 1 | - | - | NONE |

### add-TR

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | literal | - | (0,0,0,1) | 1 | 1 | N7 |
| 2 | `[0,1]@10` | literal | - | (0,0,0,1) | 1 | 2 | N1 |
| 3 | `[0]@4` | add | N7, N1 | (4,4,0,3) | 11 | 13 | N8 |
| 4 | `[1]@13` | tuple | - | (0,1,0,0) | 1 | 14 | T[] |
| 5 | `[]@0` | wrong-kind/add | N8, T[] | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@10` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 12 | 1,1 | 2 | 10 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,11 | 13 | 0 | `[1]@13` tuple | (0,1,0,0) = 1 | - |
| 14 | 1,1,11,1 | 14 | 0 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 19 | 1,1,11,1 | 14 | 5 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 20 | 1,1,11,1,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,11,1,6 | 20 | 1 | - | - | NONE |

### add-NL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[0,1]@11` | literal | - | (0,0,0,1) | 1 | 2 | N0 |
| 3 | `[0]@4` | wrong-kind/add | T[], N0 | (2,0,0,1) | 3 | 5 | NONE |
| 4 | `[1]@14` | literal | - | (0,0,0,1) | 1 | 6 | N8 |
| 5 | `[]@0` | wrong-kind/add | NONE, N8 | (5,0,0,1) | 6 | 12 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 4 | 1,1 | 2 | 2 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 5 | 1,1,3 | 5 | 0 | `[1]@14` literal | (0,0,0,1) = 1 | - |
| 6 | 1,1,3,1 | 6 | 0 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 11 | 1,1,3,1 | 6 | 5 | `[]@0` wrong-kind/add | (5,0,0,1) = 6 | - |
| 12 | 1,1,3,1,6 | 12 | 0 | - | - | NONE |
| 13 | 1,1,3,1,6 | 12 | 1 | - | - | NONE |

### add-NN

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | literal | - | (0,0,0,1) | 1 | 1 | N0 |
| 2 | `[1]@6` | literal | - | (0,0,0,1) | 1 | 2 | N8 |
| 3 | `[]@0` | add | N0, N8 | (5,5,0,4) | 14 | 16 | N8 |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[1]@6` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[]@0` add | (5,5,0,4) = 14 | - |
| 15 | 1,1 | 2 | 13 | `[]@0` add | (5,5,0,4) = 14 | - |
| 16 | 1,1,14 | 16 | 0 | - | - | N8 |
| 17 | 1,1,14 | 16 | 1 | - | - | N8 |

### sub-TL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[1,0]@11` | literal | - | (0,0,0,1) | 1 | 2 | N7 |
| 3 | `[1,1]@13` | literal | - | (0,0,0,1) | 1 | 3 | N1 |
| 4 | `[1]@7` | add | N7, N1 | (4,4,0,3) | 11 | 14 | N8 |
| 5 | `[]@0` | wrong-kind/sub | T[], N8 | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[1,0]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[1,1]@13` literal | (0,0,0,1) = 1 | - |
| 3 | 1,1,1 | 3 | 0 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,1 | 3 | 10 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 14 | 1,1,1,11 | 14 | 0 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 19 | 1,1,1,11 | 14 | 5 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 20 | 1,1,1,11,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,1,11,6 | 20 | 1 | - | - | NONE |

### sub-TR

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | literal | - | (0,0,0,1) | 1 | 1 | N7 |
| 2 | `[0,1]@10` | literal | - | (0,0,0,1) | 1 | 2 | N1 |
| 3 | `[0]@4` | add | N7, N1 | (4,4,0,3) | 11 | 13 | N8 |
| 4 | `[1]@13` | tuple | - | (0,1,0,0) | 1 | 14 | T[] |
| 5 | `[]@0` | wrong-kind/sub | N8, T[] | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@10` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 12 | 1,1 | 2 | 10 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,11 | 13 | 0 | `[1]@13` tuple | (0,1,0,0) = 1 | - |
| 14 | 1,1,11,1 | 14 | 0 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 19 | 1,1,11,1 | 14 | 5 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 20 | 1,1,11,1,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,11,1,6 | 20 | 1 | - | - | NONE |

### sub-NL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[0,1]@11` | literal | - | (0,0,0,1) | 1 | 2 | N0 |
| 3 | `[0]@4` | wrong-kind/add | T[], N0 | (2,0,0,1) | 3 | 5 | NONE |
| 4 | `[1]@14` | literal | - | (0,0,0,1) | 1 | 6 | N8 |
| 5 | `[]@0` | wrong-kind/sub | NONE, N8 | (5,0,0,1) | 6 | 12 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 4 | 1,1 | 2 | 2 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 5 | 1,1,3 | 5 | 0 | `[1]@14` literal | (0,0,0,1) = 1 | - |
| 6 | 1,1,3,1 | 6 | 0 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 11 | 1,1,3,1 | 6 | 5 | `[]@0` wrong-kind/sub | (5,0,0,1) = 6 | - |
| 12 | 1,1,3,1,6 | 12 | 0 | - | - | NONE |
| 13 | 1,1,3,1,6 | 12 | 1 | - | - | NONE |

### sub-NN

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | literal | - | (0,0,0,1) | 1 | 1 | N0 |
| 2 | `[1]@6` | literal | - | (0,0,0,1) | 1 | 2 | N8 |
| 3 | `[]@0` | sub | N0, N8 | (5,1,0,4) | 10 | 12 | N0 |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[1]@6` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[]@0` sub | (5,1,0,4) = 10 | - |
| 11 | 1,1 | 2 | 9 | `[]@0` sub | (5,1,0,4) = 10 | - |
| 12 | 1,1,10 | 12 | 0 | - | - | N0 |
| 13 | 1,1,10 | 12 | 1 | - | - | N0 |

### mul-TL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[1,0]@11` | literal | - | (0,0,0,1) | 1 | 2 | N7 |
| 3 | `[1,1]@13` | literal | - | (0,0,0,1) | 1 | 3 | N1 |
| 4 | `[1]@7` | add | N7, N1 | (4,4,0,3) | 11 | 14 | N8 |
| 5 | `[]@0` | wrong-kind/mul | T[], N8 | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[1,0]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[1,1]@13` literal | (0,0,0,1) = 1 | - |
| 3 | 1,1,1 | 3 | 0 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,1 | 3 | 10 | `[1]@7` add | (4,4,0,3) = 11 | - |
| 14 | 1,1,1,11 | 14 | 0 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 19 | 1,1,1,11 | 14 | 5 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 20 | 1,1,1,11,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,1,11,6 | 20 | 1 | - | - | NONE |

### mul-TR

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | literal | - | (0,0,0,1) | 1 | 1 | N7 |
| 2 | `[0,1]@10` | literal | - | (0,0,0,1) | 1 | 2 | N1 |
| 3 | `[0]@4` | add | N7, N1 | (4,4,0,3) | 11 | 13 | N8 |
| 4 | `[1]@13` | tuple | - | (0,1,0,0) | 1 | 14 | T[] |
| 5 | `[]@0` | wrong-kind/mul | N8, T[] | (5,0,0,1) | 6 | 20 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@10` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 12 | 1,1 | 2 | 10 | `[0]@4` add | (4,4,0,3) = 11 | - |
| 13 | 1,1,11 | 13 | 0 | `[1]@13` tuple | (0,1,0,0) = 1 | - |
| 14 | 1,1,11,1 | 14 | 0 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 19 | 1,1,11,1 | 14 | 5 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 20 | 1,1,11,1,6 | 20 | 0 | - | - | NONE |
| 21 | 1,1,11,1,6 | 20 | 1 | - | - | NONE |

### mul-NL

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0,0]@8` | tuple | - | (0,1,0,0) | 1 | 1 | T[] |
| 2 | `[0,1]@11` | literal | - | (0,0,0,1) | 1 | 2 | N0 |
| 3 | `[0]@4` | wrong-kind/add | T[], N0 | (2,0,0,1) | 3 | 5 | NONE |
| 4 | `[1]@14` | literal | - | (0,0,0,1) | 1 | 6 | N8 |
| 5 | `[]@0` | wrong-kind/mul | NONE, N8 | (5,0,0,1) | 6 | 12 | NONE |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0,0]@8` tuple | (0,1,0,0) = 1 | - |
| 1 | 1 | 1 | 0 | `[0,1]@11` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 4 | 1,1 | 2 | 2 | `[0]@4` wrong-kind/add | (2,0,0,1) = 3 | - |
| 5 | 1,1,3 | 5 | 0 | `[1]@14` literal | (0,0,0,1) = 1 | - |
| 6 | 1,1,3,1 | 6 | 0 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 11 | 1,1,3,1 | 6 | 5 | `[]@0` wrong-kind/mul | (5,0,0,1) = 6 | - |
| 12 | 1,1,3,1,6 | 12 | 0 | - | - | NONE |
| 13 | 1,1,3,1,6 | 12 | 1 | - | - | NONE |

### mul-NN

| Step | Site | Event | Operands | (A,R,T,W) | Debit | Cum. | Paid value |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `[0]@4` | literal | - | (0,0,0,1) | 1 | 1 | N0 |
| 2 | `[1]@6` | literal | - | (0,0,0,1) | 1 | 2 | N8 |
| 3 | `[]@0` | mul | N0, N8 | (5,5,0,4) | 14 | 16 | N0 |

| B | Paid debits | Used | Remaining | First unpaid site and event | Unpaid (A,R,T,W) = total | Return |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | - | 0 | 0 | `[0]@4` literal | (0,0,0,1) = 1 | - |
| 1 | 1 | 1 | 0 | `[1]@6` literal | (0,0,0,1) = 1 | - |
| 2 | 1,1 | 2 | 0 | `[]@0` mul | (5,5,0,4) = 14 | - |
| 15 | 1,1 | 2 | 13 | `[]@0` mul | (5,5,0,4) = 14 | - |
| 16 | 1,1,14 | 16 | 0 | - | - | N0 |
| 17 | 1,1,14 | 16 | 1 | - | - | N0 |

