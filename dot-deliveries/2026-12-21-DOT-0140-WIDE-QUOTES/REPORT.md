# PASS — bounded quote and reservation model (author evidence)

**INFERENCE.** All 147 ordered invoices matched in every component and in the total. In 441 fresh, single-request payment trials, all 147 shortfalls preserved the full balance with zero failed debit and no callback; all 294 affordable trials debited exactly the invoice before calling the callback once. All nine zero-width quotations rejected before payment. The largest modeled number had 201 bits; no check was capped. This is a result about the source-derived count model, not a result from a Loom or OCaml execution.

## 1. What the source quotes

**SOURCE.** At public commit `928720a550f0a51cc93b88a417163b16562f5a94`, `compiler/METER.md:7–9,18–20` sets out four natural-valued components under the provisional Milestone B price table. The premise is two already obtained natural operands of **positive measured widths** `a,b` in that order, with `m=max(a,b)`. The size-level API can quote those widths directly. A width is a count, not the operand or a test of the physical capacity to store that operand. Here C denotes the single fuel charge, not a separate construction balance.

| Event | A: argument parts | R: prospective reservation | T: temporary parts | W: work | C: full invoice |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Arithmetic Add` | a+b | m+1 | 0 | m | a+b+2m+1 |
| `Arithmetic Sub` | a+b | a | 0 | m | 2a+b+m |
| `Arithmetic Mul` | a+b | a+b | 0 | a×b | 2(a+b)+a×b |

**SOURCE.** Routes and exact operations (line numbers are in the pinned files):

- `compiler/src/checker.mli:1` names the three primitives. `compiler/src/meter.ml:47–57` routes their arithmetic events to the corresponding rows, and `:34–45` supplies A/R/T/W selector tokens in that order. `:62–79` computes the maximum by `Natural.compare`, the sum and extra part by `Natural.add`, the product by `Natural.mul`, and the total by two component-pair sums followed by one final sum. The subtraction reservation is the **left width**, not an integer subtraction of widths.
- `compiler/src/meter.ml:83–97` rejects a zero *measurement* at `natural_bits`, before `price` returns a known bill. For value-level quotation, `Natural.bit_length` of zero is zero (`compiler/src/natural.ml:156–166`); `part` then takes the maximum with one, making the measured width of natural zero **one**. `compiler/src/meter.mli:32–40` distinguishes the value- and width-level calls. The nine rejects are invalid size-level arguments, not Loom fuel stops.
- `compiler/src/natural.ml:1–29,31–42,82–110,112–131,133–154` supplies normalized little-endian radix-2^30 limbs: highest nonzero limb first for comparison after the length check, propagation of carry for addition, borrow for truncated subtraction, and schoolbook multiplication. Each product partial is at most `(2^30)^2−1`, within the required 63-bit native OCaml integer. The size quote uses the Natural carrier for these counts. There is no need to narrow a measured count, work product, or debit to a host integer.
- `compiler/src/meter.ml:109–119,121–148` initializes `used=0`, compares remaining against the whole known invoice, and stops only for `remaining < C`. A shortfall latches its event, location, known invoice and unchanged accounting with failed debit zero. An affordable positive invoice commits the `Natural.add` to used and `Natural.sub` from remaining before invoking the callback. `compiler/src/meter.mli:10–23,42–44` exposes the corresponding bill, stop and callback contract. The single fresh request has no contention. Nothing here tests retries, a later request on a stopped meter, callback exceptions, or actual result allocation.

## 2. Independent paths, bounds, and results

**INFERENCE.** The equation path was taken directly from the document table. The selector path parses the actual `row_of` and `provisional_prices` blocks of the verified `meter.ml`, checks the component arms and quotation/payment premises, and gives those tokens their own bounded limb arithmetic. It does not execute repository code. Each component and total is decoded and compared against the integer-equation path. The two payment decisions are derived separately (limb comparison/reservation versus the direct inequality and balance difference); both serialize the same fields. A separate readback checked the published domain, matching invoices, initial/final accounting, callbacks and stop/rejection fields. This readback is still author evidence.

| Starting balance per invoice | Result | Debit | Final (used, remaining) | Callback count | Cases |
| --- | --- | ---: | ---: | ---: | ---: |
| C−1 | `fuel.insufficient`; known invoice retained | 0 | (0, C−1) | 0 | 147 |
| C | affordable at equality | C | (C, 0) | 1 | 147 |
| C+1 | affordable with one left | C | (C, 1) | 1 | 147 |

**INFERENCE.** All 441 preserve `used+remaining=budget` and the amount reserved is the total, not just R. Each success records what the callback saw after the committed debit; each stop records the failed event and zero failed debit. The size-level rejects have no quote, actual event, accounting, failed-debit field value, or payment; the requested primitive is identified separately. The tested callback counts invocations and captures accounting only. No primitive result was built or looked up.

**INFERENCE.** The seven labels in `CASES.json` are counts; the full decimal invoice and payment records are in `WIDTHS.json`, in operation, left-width, then right-width order. Both operand orders straddling the host integer crossing are present. For example, with K=2^62:

| Ordered Sub widths | A | R | T | W | C |
| --- | ---: | ---: | ---: | ---: | ---: |
| (K−1, K) | 2K−1 | K−1 | 0 | K | 4K−2 |
| (K, K−1) | 2K−1 | K | 0 | K | 4K−1 |
| (K, K+1) | 2K+1 | K | 0 | K+1 | 4K+2 |
| (K+1, K) | 2K+1 | K+1 | 0 | K+1 | 4K+3 |
| (K−1, K+1) | 2K | K−1 | 0 | K+1 | 4K |
| (K+1, K−1) | 2K | K+1 | 0 | K+1 | 4K+2 |

All three charges are nondecreasing in each width. At H=2^100+3, the largest is Mul(H,H): A=R=2H, T=0 and W=H²; C=H²+4H=2^200+10·2^100+21. It and C+1 have 201 bits. The full decimal maximum cost is `1606938044258990275541962092353839108524485287797759867355157`. No input was raised to, shifted by, or expanded into a number of any measured width. The only unbounded quantities discussed are mathematical bounds, not allocated objects.

## 3. Falsifying controls

**PROPOSED controls, executed in the synthetic model.** In each row the authentic and changed outcome differ. These are changes to the model, not defects found in the pinned implementation.

| Changed model | Small separating case | Authentic → changed |
| --- | --- | --- |
| Narrow counts modulo 2^62 | Add(K,1); first positive count to wrap to zero | Known quote → pre-payment rejection |
| Narrow counts modulo 2^62 | Add(K+1,1), budget 5; first nonzero wrapped width | C=3K+5, stop → C=5, callback |
| Use right width instead of left for Sub | Sub(1,2) at 6 and Sub(2,1) at 6 | C=6, callback → C=7, stop; reversed, C=7, stop → C=6, callback |
| Use maximum instead of product for work | Mul(2,2), budget 10; with one width one the selectors agree | C=12, stop → C=10, callback |
| Drop the additional reserved part | Add(1,1), budget 4 | C=5, stop → C=4, callback |
| Require remaining strictly greater than cost | Add(1,1), budget 5 | C=5, callback → same invoice, stop |

Seven control records are additional to the main ledger. Six use one changed payment request each; two of those also use a separate authentic baseline request because their budgets are outside the normal C±1 cases. The other four reuse the original payment records, and the zero-wrap control adds a quotation rejection without payment.

## 4. Standing and review

**SOURCE.** `compiler/METER.md:3,26,34,38–42` identifies the prices as provisional, separates host allocation from mathematical exactness, and notes unsettled evidence beyond these rows.

**INFERENCE.** The exact file hashes matched before the checker parsed any source. Python 3.12.16 standard library only; a 1 GiB address-space limit and 256-bit modeled-value ceiling applied. The domain was capped by the seven fixed width counts, three operations, three starting balances and nine zero-width inputs, with the fixed controls counted separately. `PREDICTION_SEAL.log` binds the pre-run fixture and predictions; `INPUT_CHECK.log`, `RUN.log`, and `READBACK.log` give the commands, UTC timestamps and exits. See `COMMANDS.md` for replay.

**NOT RUN.** No repository code, native execution, compiler, whole suite, actual arithmetic operand/result construction, memory-capacity experiment, value-level quote replay, or unrelated price row was run. The model does not establish adopted prices, host-capacity limits, correctness of primitive results, or implementation acceptance. It supports no change of Loom sort, theory, model or carrier.

**PROPOSED independent review.** If Codex G is available and independent of the fixture and model authors, recompute the equation table and maximum bit lengths from the five pinned public files, then derive each budget outcome and compare the serialized bytes using an independently written finite check. Include both orders around K; do not run the author scripts. Independence and availability have not been confirmed here; no reviewer was contacted.
