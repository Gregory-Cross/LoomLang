# SEALED — the paid callback can fail without refunding the arithmetic invoice

**INFERENCE (bounded author desk evidence).** In the pinned source, the cut that changes the report is the successful meter reservation, not the numerical calculation or the store lookup. A host fault before reservation leaves three structural units spent; a host fault at any of the three reached callback cuts leaves the full amount spent. The latter three have the same public report for the same invocation and exception, even when an instrumented store already contains a new result. Two models agreed on all **990 paths**, and a separate packet audit checked both equivalence partitions and all **720 adjacent-cut comparisons**. No native run, real fault injection, timing/frequency test, or capacity claim.

## Source and premises

**SOURCE.** All ten paths were read as text from LoomLang commit `554bea9417426cbcedfb2d0117e2b274058d5a66`; verified SHA-256 values are in [INPUT_BINDINGS.json](INPUT_BINDINGS.json). `compiler/PRIMITIVES.md:9,13–26` separates ordered operand acquisition, one known invoice, payment and the callback. `compiler/METER.md:13–26,30–42` describes the boundary and expressly leaves the tariff provisional. Neither these observations nor this report adopt prices.

| Source (at pin) | What it fixes within this panel |
|---|---|
| `compiler/src/driver.ml:123–143`, `reader.ml:194–225,273–285` | Fresh store shared by reading and evaluation. The reader calls the natural store when parsing the literal; the driver assumes an admitted source before switching to evaluate and records the meter before execution. |
| `compiler/src/eval.ml:25–32,39–64,77–100` | Evaluate the supplied input in the same store; call entry-attempt before Entry payment. Entry, left Variable, right Literal then primitive dispatch; Return comes after the obtained value. Source sites retain original definition, path and byte offset. |
| `compiler/src/meter.ml:34–44,64–97,121–148` | The positive bill is compared against the balance, then the replacement accounting is installed by compare-and-set before the callback; an unfunded or latched stop does not run the callback. There is no refund handler around `build bill`. The state after an abstract pre-commit interruption is not an assumption about a partially completed host call. |
| `compiler/src/primitives.ml:6–19`, `natural.ml:25–29,95–161` | Quote first; callback selects exact natural add/truncated sub/mul, then calls `Store.natural` once on that returned number. Quote arithmetic on widths is **not** the result calculation. The callback's internal host work is not physical-memory evidence. |
| `compiler/src/value.ml:94–114` | Built-in none already stored. On an existing natural, successful interning returns the stored node; otherwise insert a new node. A successful lookup with no insertion does not imply no temporary work or allocation. |
| `compiler/src/driver.ml:76–84,110–114,133–143,149–165`, `reader.ml:46–50`, `run_record.ml:59–106,108–125` | Host memory/stack exceptions escape evaluation to tool-error reporting, with phase fact `evaluate`, exit 4, and no value, location or invoice. The report reads the meter's then-current balance. Fuel-stop report has `fuel.insufficient`, exit 2, exact failed site/invoice and failed debit 0. Success is `value.returned`, exit 0, after free return and assumed successful rendering/reporting. |

**INFERENCE.** The exact subject bytes are ASCII `def main[x]=OP[x,K]` without a final LF; the report models a single resolved definition at index 0. Its arithmetic head is byte 12 at path `[]`, variable byte 16 at `[0]`, literal byte 18 at `[1]`; entry has no source path or offset. Reader-owned and input-interned nodes are already present before the modeled Entry. Initially there are 2 nodes when `x=K`, 3 otherwise (including builtin none); e.g. truncated subtraction can newly intern 0 when neither operand is 0. No property of the parsed or admitted program beyond the supplied premise is inferred.

Set `a = max(1, bit_length(x))`, `b = max(1, bit_length(K))` and `m = max(a,b)`. In this panel the prefix is `P = 1 + 1 + 1 = 3` and the total is `C = P + Q`, with `Q = a+b+(m+1)+m` for add, `a+b+a+m` for sub, and `2(a+b)+ab` for mul. See [FIXTURES.tsv](FIXTURES.tsv) for all 18 values, freshness and exact budgets and [CUTS.json](CUTS.json) for the full component tuples. These are charged even on a reuse. Budget `P-1` pays Entry and Variable then stops at the literal; `P` and `C-1` obtain the operands, but fail reservation if neither quote-phase fault is selected. A quote-stage exception may be reported even with not enough money for the later arithmetic reservation: the source has not checked that invoice yet. Equality at `C` covers the charge.

## Cut comparisons

**INFERENCE.** Each cut is a boundary between complete operations, not a failure partway through arithmetic, table insertion or CAS. The first unpaid site or reached exception wins. Each symbolic path carries an ordered event list, balances, first event or exception, started, terminal phase, invoice/debit where applicable, value presence, and model-only counters. `quoted`, `computations` and `lookups` count completed actions; `callback_entries` counts a reached paid callback including its first-instruction cut. At an after-lookup cut the store operation has returned, but the callback and evaluator have not returned.

| Adjacent cuts | Earliest model-only difference when both reach | Public difference under equal subject, budget and fault kind |
|---|---|---|
| Enter quote → quote ready | Exact quote now complete | None; same tool classification and used 3. Smallest jointly reachable budget 3. |
| Quote ready → callback entry | Reservation committed; callback entered | At `C` or above, used changes 3 to `C`; first affordable example is sub(0,0) at 7. At budget 3 (or `C-1`) the late cut is not reached and the terminal shifts from early tool fault to unpaid arithmetic. |
| Callback entry → number ready | Selected exact operation has returned a number | None; used `C`, no value in report. First affordable example sub(0,0), budget 7. |
| Number ready → lookup done | One successful lookup, with possible insertion | None; used `C`, no value in report. Sub(0,0), budget 7 distinguishes lookup count with reuse, while sub(1,7), budget 11 distinguishes an added 0 node. |

**INFERENCE.** Both error kinds preserve these partitions but have different public codes, `tool.host_memory` and `tool.host_stack`. Public equivalence is defined within a fixed invocation (same source, input, entry, tool identifiers and budget). `CUTS.json` compares the nonconstant fields structurally, with exact integers for accounting rather than native JSON's decimal string encoding, and with the returned one-natural graph in the modeled value slot. The public projection has no cut label, store counters or internal terminal-step location for host faults; it is not claimed as a byte-for-byte native capture. `public_equivalence_classes` and `model_state_classes` contain distinct partitions. Neither projects an opaque construction failure inside a library call to a successful lookup or claims rollback. Reporting—including any rendering limit—is assumed to succeed in this panel.

## Executed and audited

**SOURCE (new author evidence).** [PREDICTIONS.md](PREDICTIONS.md) was frozen before execution. [check_cuts.py](check_cuts.py) constructs an explicit next-action/exception machine, with positive debit and an interner model, and a separate case table driven by prefix endpoints and which cuts are reachable. Price calculations use bit-length versus place doubling; the table has no mutable meter, callback, exception or interner. They compare full rows; on discrepancy the script displays the first labelled row and both observed states. [audit_packet.py](audit_packet.py) checks the exported data without importing either model. Reproduce using [RUN_LOG.txt](RUN_LOG.txt).

| Quantity | Executed result |
|---|---:|
| Inputs × labelled budgets × directions | 18 × 5 × 11 = 990 |
| Public fuel stops / tool faults / returns | 450 / 504 / 36 |
| Reached / masked scheduled exceptions | 504 / 396 |
| Callback entries / returned numerical calculations / completed lookups | 252 / 180 / 108 |
| Lookups adding a logical natural node | 54 of 108 (9 of 18 mathematical subjects produce fresh content) |
| Public equivalence classes / model-state classes | 306 / 594 |
| Adjacent cut pairs, public same / different | 576 / 144 |
| Public differences with both cuts reached / one cut reached | 72 / 72 |
| Longest trace / largest store | 13 of 24 transitions / 4 of 16 nodes, no caps |
| First model discrepancy | None |

**SOURCE (new author evidence).** All six requested changes alter a bounded test. `CUTS.json` includes the first paired witness and both full outcomes. Some controls deliberately change only instrumentation, even though a subsequent source-derived observable might be designed to expose them.

| Planted change | Differing rows | Differing public projections | First witness by fixture order |
|---|---:|---:|---|
| Refund on callback exception | 216 | 216 | add(0,0), C, memory at callback entry |
| Relabel host fault as fuel exhaustion | 504 | 504 | add(0,0), P, memory at quote entry |
| Reserve before quote boundary | 792 | 288 | add(0,0), P, baseline (loses the quote) |
| Look up an unpaid result | 252 | 0 | add(0,0), P, baseline |
| Every lookup inserts | 54 | 0 | add(0,0), C, baseline |
| Run a later scheduled cut after an earlier stop | 396 | 396 | add(0,0), P−1, memory scheduled at quote entry |

**PROPOSED.** For a future, separately approved test, record quote completion, successful reservation, numerical callback return, and successful interner hit/insert separately. A public used-fuel equality can test the reservation distinction, but it cannot establish a lookup or recover the faulting cut within the callback. No source patch, rule adoption or implementation approval is claimed.
