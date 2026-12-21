# 0142 · Fixture replay

**Verdict: SEALED for the bounded author replay.** All 12 published fixture projections match the independent source/argv interpreter. All 75 generated fuel-boundary starts match a separately hand-derived prefix, both at the report and at every attempted event. All 13 single-change controls were detected at their intended field or structural boundary. No fixture discrepancy was observed. This is not native, whole-suite, installation, or independent review evidence.

## Inputs and prediction boundary

**SOURCE.** Public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`. All 14 selected public repository files passed SHA-256 at that commit in a separate no-checkout public clone. The corpus `compiler/fixtures/conformance/cases.jsonl:1–12` has 12 distinct IDs, 6 trace and 6 paper, and SHA-256 `d2120a1af00987b3a95427bc255e9a1c2c0a113bf60cedc496cf62f00ecd3f5d`. All other referenced paths, captures and imports remained opaque. No repository code ran.

**INFERENCE.** The input-only split keeps source, argv, ID and inert provenance. `@PROGRAM@` supplies precisely the UTF-8 bytes of current `source`; it is never a file path. Historical text is kept in a separate key and never selected for execution. The fixture was visible; this is not a blinded experiment. The predictor read no expectation values. The report and event predictions froze at SHA-256 `2382136435737346713bcb0656be55acac0f4ff2fa2628be9e560107c5f85ce2` in `RUN.log` before the expected-side projection was accessed. The adapter uses the expected object's field *shape* only; it does not use any expected value to fill a prediction.

| Modeled step | Defining public material at the pin |
| --- | --- |
| Argv and reporting context | `DRIVER.md:9–15`; `compiler/src/driver.ml:3–47`; `run_record.ml:41–59,97–125` |
| Supplied source, EOF and refusal | `DRIVER.md:17–21`; `driver.ml:51–97,116–129`; `READER.md:23–44`; `reader.ml:122–187,194–270,276–289`. Check the byte ceiling before decode, complete decode before lexing, and complete lexing before parsing. No prefix source digest. |
| Admission and identity of occurrences | `CHECKER.md:7–14,20–43`; `checker.ml:64–88,94–148,170–244`. Written definition indices, fixed unary slot/call target, whole-file checks before entry. |
| Evaluation order, locations, returns | `EVALUATOR.md:9–30`; `eval.ml:25–32,39–99`. Root path is empty; entry path/offset are null; children are zero-based; a callee begins at its own root. |
| Quotes, balance, constructors | `METER.md:7–32,38–42`; `meter.ml:34–45,64–104,121–148`; `PRIMITIVES.md:9–26`; `primitives.ml:6–19`. Full A/R/T/W quote before payment; no construction or result lookup on the first unpaid event. |
| Terminal projection and returned graph | `DRIVER.md:25–45`; `driver.ml:130–147`; `run_record.ml:67–125,129–185`. Status/exit, event and facts, nulls, strings for exact naturals, depth-first left-to-right IDs, ordered field references. |

Bare implementation filenames in this table denote `compiler/src/`. The reviewed tariffs are provisional. The model uses exact integer arithmetic in the natural carrier; it does not infer a different Loom sort, theory, or adopted tariff.

## Baseline comparisons

**INFERENCE, executed.** The compared objects are the corpus projections, with every expected field checked recursively: status, code, integer exit, entry name and definition index, quoted input, quoted `[budget,used,remaining]`, started, bound, effective limits, location, invoice, value graph and facts. The projection's `bound` bit is availability of the complete-byte length and SHA together, not successful admission or a build receipt. Model-side complete-source values are retained in `PREDICTIONS.json`. Explicit nulls, missing/extra keys, JSON types, string spellings and array order are distinguished. Duplicate keys are rejected at any nesting level. The 390 positions include container positions, not just scalars. No raw native report bytes or build identity are being compared.

Locations below are `owner/path/offset` in zero-based source bytes. “Used / left” is before the first unpaid event or at the terminal outcome.

| Current fixture | Budget | Outcome and first boundary | Used / left |
| --- | ---: | --- | ---: |
| trace.argument-order | 3 | exit 2; Add at `0/[0]/16`, quote 11 | 3 / 0 |
| trace.carry-one-short | 196 | exit 2; Add at `0/[]/12`, quote 194 | 3 / 193 |
| trace.borrow-one-short | 198 | exit 2; Sub at `0/[]/12`, quote 196 | 3 / 195 |
| trace.renamed-offset | 0 | exit 3; `read.character`, `#` byte 20, code point 35; complete source bound | 0 / 0 |
| trace.renamed-cap-exact | 2 | exit 0; return empty tuple at exact 19-byte source cap | 2 / 0 |
| trace.renamed-cap-short | 2 | exit 4; cap 18, first disallowed count 19; null identity and location, pre-entry | 0 / 2 |
| paper.R-mul | 24 | exit 0; return 49 | 24 / 0 |
| paper.R-demo | 68 | exit 0; return tuple [8,0,49] | 68 / 0 |
| paper.R-demo-spare | 69 | exit 0; same graph, one unit spare | 68 / 1 |
| paper.F-mul-one-less | 23 | exit 2; Mul at `0/[]/12`, quote 21 | 3 / 20 |
| paper.F-left-to-right | 3 | exit 2; second literal of right Mul at `0/[1,1]/24`, quote 1 | 3 / 0 |
| paper.F-demo-one-less | 67 | exit 2; outer Tuple at `1/[]/34`, quote 15 | 53 / 14 |

Every fuel failure retains its first stopped site and previous debit, with zero debit and null construction for the failed operation. Each pre-entry case has no execution charge or attempt. The report says started at the entry attempt, even one left unpaid by budget zero.

## Hand schedules and constructed boundaries

**INFERENCE.** In `HAND-TABLE.json`, every event's owner, path, offset, ordered obtained operands, quote, running positive cumulative cost and paid result/effect were derived first with fuel ignored. An internal desk check reconstructed the schedules and aggregate counts without reading expected values. This was a cross-check within the author work, not an independent review. `GENERATED.json` selects zero plus `C-1,C,C+1` at every positive cumulative cost `C`, deduplicating by source bytes, nonfuel argv in written order, and fuel. There are seven admitted groups, covering ten baseline rows; the other two keep their original refusal boundaries. Covered returns at cost zero are events but create no new boundary. The prefix checker truncates the table at the first cumulative cost greater than the budget; it does not invoke the interpreter, its resolver, price function, or renderer.

| Admitted group | Positive cumulative costs | Generated / matched | Generated attempts |
| --- | --- | ---: | ---: |
| argument-order | 1, 2, 3, 14, 15, 26 | 12 / 12 | 55 |
| carry | 1, 2, 3, 197 | 8 / 8 | 28 |
| borrow | 1, 2, 3, 199 | 8 / 8 | 28 |
| exact-cap empty tuple | 1, 2 | 4 / 4 | 9 |
| mul | 1, 2, 3, 24 | 8 / 8 | 28 |
| demo | 1, 2, 3, 4, 5, 18, 19, 20, 30, 31, 32, 53, 68 | 23 / 23 | 214 |
| left-to-right | 1, 2, 3, 4, 25, 45 | 12 / 12 | 57 |
| **Total** | 47 full-cost attempts, including 8 covered returns | **75 / 75** | **419** |

**INFERENCE, argument order.** With input 4, the left child of `sub[add[x,1],2]` first buys the two leaf values after entry. At 3, the inner Add needs `(4,4,0,3)=11` and fails at `0/[0]/16`; outer right literal 2 at offset 25 has not been visited. By contrast, `add[1,mul[7,7]]` buys the root's left literal at offset 16 before entering its right child. At 3 the first 7 at offset 22 is paid; the second 7 at offset 24 is unpaid, before even quoting Mul. At full fuel the right Mul returns 49, leading to a 20-unit Add `(7,7,0,6)` and result 50. These two budget-3 stops distinguish left-subtree and right-subtree stopping without reversing the program. The carry control's bit lengths (64, 1) give Add `(65,65,0,64)`; one more fuel gives `2^64`. The borrow control's widths (65, 1) give Sub `(66,65,0,65)`; one more gives `2^64-1`. Neither one-short fixture builds the final natural.

**INFERENCE, multiplication and the full demo.** Both written 7 occurrences pay separately. Widths (3, 3) give Mul `(6,6,0,9)=21`; entry plus the two literal payments raise the complete isolated run to 24. At 23 the pre-Mul balance is 20, not a partial product debit. The same Mul in the demo has the same invoice and value, but sits at owner 1, path `[2]`, offset 58. With `main` at index 1, entry, the caller's x at 46 and its call at 40 take cumulative fuel to 3. The callee `twice` at index 0 separately pays for x at offsets 17 and 19; then Add of 4 and 4 at its root costs 13, leaving cumulative 18 and result 8. Its free return has the callee root site. The caller resumes: literals 2 and 5, then Sub `(5,2,0,3)=10` floored to 0, take the cumulative cost to 30. The two 7s and Mul take it to 53. The already obtained values have bit widths 4, 1 and 6. The tuple invoice `(11,4,0,0)=15` therefore takes the total to 68. The graph preorder is root tuple node 0 with refs [1,2,3] to naturals 8, 0 and 49 respectively. At 67 the earlier paid prefix is retained, but the outer tuple cannot run with 14 remaining; no returned graph is published. At 68 it and the free return complete, and at 69 the same graph and charges leave 1. The demo's byte length of 68 includes the final LF; equality to the fuel total is incidental.

**INFERENCE, three renamed source boundaries.** The invalid current `tuple[1,#]` is 22 bytes, with `#` at offset 20; the separate historical `row[1,#]` is 20 bytes, with `#` at 18. Reader failure still binds the complete *current* bytes. The current `tuple[]` source is 19 bytes; the historical `row[]` source is 17. At cap 19 the current source reaches EOF and returns the zero-field tuple: entry quote `(0,0,0,1)`, tuple quote `(0,1,0,0)`, and the free return. At cap 18 the current input cannot complete, and the first disallowed count is 19, the last `]` byte at offset 18; the public stop's source offset, length and digest are null. Historical spelling is not a substitute at either cap: `row` is an ordinary name here (`READER.md:21`, `CHECKER.md:3`, `checker.ml:100–106)). No source limit was relaxed and no historical execution was run.

## Coverage and separating edits

| Executed comparison class | Cases | Returned / fuel / refusal / fault | Attempts | Positive paid / covered return / unpaid |
| --- | ---: | ---: | ---: | ---: |
| Published baseline projection | 12 / 12 | 4 / 6 / 1 / 1 | 72 | 59 / 7 / 6 |
| Generated hand-prefix report + ledger | 75 / 75 | 14 / 61 / 0 / 0 | 419 | 329 / 29 / 61 |

The ten admitted baseline rows also matched their hand-prefix reports and ledgers, separate from the baseline expected-side comparison. The largest run used 15 of 128 attempts and 4 of 64 graph nodes. `LEDGER.json` holds model and hand traces with one-based ordinal, site, ordered operands, invoice, balance before/after, paid bit, debit, delivered value and construction effect. “Lookup or construct” records the semantic callback/action on payment, not physical allocation, interner hit/miss, or a separate cell budget. `REPLAY.json` records every comparison, count and first difference. All original first differences are null.

**INFERENCE, executed negative controls.** `CONTROLS.json` checks each changed candidate against a matching unmodified reference. These are evidence edits, not executions of modified Loom sources or of production binaries.

| Single change | First distinguishing field or boundary |
| --- | --- |
| Premature failed-operation debit, 0→1 | `/facts/failed_operation_debit` |
| Replace callee owner 0 with caller 1 at demo fuel 3 | attempt `/3/at/definition_index` |
| Reverse 2,5 at the demo Sub | attempt `/9/operands/0` |
| Remove the second equal-valued x occurrence | attempt array length |
| Report cap 18 in place of first disallowed count 19 | `/facts/observed_at_least` |
| Use historical byte offset 18 rather than current 20 | `/at/2` |
| Swap two node records without changing IDs | `/value/nodes/1/id` |
| Swap two root field refs without changing nodes | `/value/nodes/0/fields/0` |
| Put a leading zero on the quoted 49 | `/value/nodes/0/decimal` |
| Substitute the JSON integer 49 for the quoted 49 | same field, type mismatch |
| Add an unexpected nested field | `/value/nodes/0/extra` |
| Omit explicit null invoice | `/invoice` |
| Repeat the nested event key with identical text | strict JSON duplicate-key rejection |

Propagating caller ownership across an activation or merging equal values into one *occurrence* would first show at demo fuel 3 or 4, before its successful return. In the Sub order control, genuinely reversing the operands would also change result 0→3 and reservation 2→3. Comparing only a commutative result or a total debit would miss some of these changes. No fixture disagreement or unresolved model mismatch was observed. If a replay differs from the expected object, that is initially a *projection disagreement*, not by itself a compiler defect; use the independently tabled location, quote and scope to decide whether the disagreement is in the fixture, the adapter, or the model.

## Reproduction and limits

Run in a writable copy of this delivery with the pinned public fixture as `CASES`. The other 13 files are the documented evidence for prediction and must be pinned when reviewing. Example:

```sh
CASES=../inputs/compiler/fixtures/conformance/cases.jsonl
(ulimit -v 1048576; timeout 30s python -B check_0142.py split "$CASES")
(ulimit -v 1048576; timeout 30s python -B check_0142.py predict)
(ulimit -v 1048576; timeout 30s python -B check_0142.py compare "$CASES")
```

**SOURCE, executed.** `RUN.log` includes the measured UTC times, tool versions, commands, serial runs, byte sizes, hashes and outcomes. Public acquisition used a no-checkout blob-filtered clone; selected paths were materialised with `git show PIN:path` and checked with `sha256sum --strict -c` on the 14 public entries. An initial cached partial clone lacked the fixture blob; no data from it were used. The authoritative origin then supplied the exact pinned tree and all 14 requested blobs without mismatch. Reproducing uses no third-party packages. Read/compare inputs are capped at 2,000,000 bytes, supplied source at 1,024 bytes, token count at 256, parse/active-call depth at 32, and natural digit input at 128. Generation is bounded to 512 cases, with 128 attempts and 64 returned-graph nodes per case. Python ran serially with a 1 GiB virtual-memory ceiling and 30-second wall limit per phase. No cap was reached.

**NOT RUN.** Native OCaml, process I/O or raw stdout framing, other profiles and suites, actual build and contract manifest identities, historical-source execution, host-fault and unavailable-bound controls, general capacity or unlisted captures, and independent review. The two exact build/contract digest values come from the unlisted generated `Driver_identity` in `run_record.ml:111–112`. The fixtures do not request these values; the model marks them unavailable rather than filling them or pretending they are null. The work makes no claim about unrelated inputs, native resource use, or compiler correctness outside this bounded public subset.

**PROPOSED.** A later independent review can rederive the demo at budgets 3, 4 and 67 directly from the pinned source and compare the ledger before considering any broader oracle; the callee-owner and repeated-read distinctions go away if only returned graphs are reviewed.
