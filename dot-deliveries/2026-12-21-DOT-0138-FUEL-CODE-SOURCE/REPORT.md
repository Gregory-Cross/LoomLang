**PASS (bounded source and author model only).** The pinned driver forwards the stop cause through the defining two-arm match. Both exact literals matched the hand predictions. All 24 synthetic projections matched, all eight negative controls were rejected, and byte replay reproduced `CODES.json`. No compiler, full record, or runtime reachability test was run.

# 0138 · Fuel stop codes from source

Public base: LoomLang `928720a550f0a51cc93b88a417163b16562f5a94`. All seven public blob digests matched. The premise is an evaluator error carrying a meter stop. Exit 2 below assumes successful report encoding and writing.

## Source trace

| Boundary | Precise pinned source | What it establishes |
| --- | --- | --- |
| Driver receives the stop | `compiler/src/driver.ml:1,133–143` | `open Run_record` brings `stopped` into scope. The driver creates the fresh meter, calls `Execute.run`, and the `Error stop` branch is exactly `stopped stop` (139). It is not the result-display branch. |
| Formatter keeps separate selectors | `compiler/src/run_record.ml:75–95` | The location comes from `stop.Meter.at`; lines 79–88 select the event and operation fact, 90–93 select invoice or reason, and 94 reads the failed debit from the stop. At line 95 the exact forwarding is `outcome ~at ?invoice ~facts Out_of_fuel (Meter.stop_code stop.Meter.cause)`. The call passes neither the event nor the payload separately. |
| Interface | `compiler/src/meter.mli:10–23,30–36,42–44` | Both cause constructors and `val stop_code : stop_cause -> string` are declared. The signature does not specify the literals, require that the two causes yield different strings, say how any payload is used, prove termination, or prove the driver uses this function. |
| Definition | `compiler/src/meter.ml:117–119` | The two wildcard payload patterns select only on the cause constructor. They return `"fuel.insufficient"` and `"fuel.bound_unavailable"` respectively, without computing from the invoice, reason, or event. |
| Status, wire value and exit | `compiler/src/run_record.ml:2–16,61–73,108–109,124–125`; `compiler/src/driver.ml:145–165,169–177` | The outcome constructor is `Out_of_fuel`. The status string is `out_of_fuel`; code encoding wraps the literal in quotes without escaping any of its ASCII bytes. The invoice key is always present, with an object or JSON null. The normal report path returns `exit_code status` (driver 158); the outer exit uses `main` (174), and the status maps to 2 (run_record 70). A report fault has a separate recovery/tool-error path, so this is not an unconditional process-exit promise. |

**SOURCE.** `compiler/DRIVER.md:38–41` describes the same development-report contract. `compiler/METER.md:30–34,38–42` distinguishes a known unpaid invoice, a supplied concrete reason, and host/tool faults. Its provisional tariff standing and open concrete unavailable-bound witness remain in place.

### How a new stop can form

**SOURCE.** `compiler/src/meter.ml:109,121–148`: an existing `Stopped stop` is returned unchanged (127). For a running balance, a fresh stop captures the event, site and prior accounting, records zero failed-operation debit, and latches the replacement using compare-and-set (128–132). It returns an error; the `build` callback is called only on the success arm at 148.

- `Known bill`: compare `remaining` to the already quoted `total`. Only a strict shortfall creates `Insufficient bill.invoice` (137–139). Equality is not a shortfall. A covered positive charge commits the updated balance before `build`; the free case returns `Ok bill` without a debit (140–148).
- An explicitly supplied `Unavailable {event; reason}`: `pay` rejects a blank-after-trim reason, otherwise stores the original reason verbatim in `Bound_unavailable` (133–136). This precedes any `build` call and is independent of balance affordability. It is not the interpretation of an exhausted budget or of an exception. The estimate variant is public at `compiler/src/meter.mli:12,44`. The pinned price function returns `Known` at `compiler/src/meter.ml:79`; the structural, arithmetic (including wrong-kind), positive-width and tuple paths delegate to it (81–104). An invalid zero measurement raises instead (83–85). No current quote row emits `Unavailable`.

**INFERENCE (smallest positive and separating cases).** In the `pay` rule alone, Entry at a fresh zero balance gives the known total of one, hence an unpaid invoice and no callback. At that same zero balance the current Return quote has total zero (`compiler/src/meter.ml:39,52,64–81`) and passes the strict comparison. A Return projection made from a borrowed positive Entry invoice is therefore not a newly failed Return from its own current row. A prior latched stop does not change that: the record still describes the earlier event. These are source deductions, not evaluator executions.

## Hand prediction before checking

**PROPOSED test oracle.** `PREDICTIONS.json` contains the hand-authored table and event expectations. Its SHA-256 and clock time were recorded before either automated run, in `CHECKS.log`. Hex below is the literal ASCII payload, excluding the JSON quotes and report newline.

| Cause | Case-sensitive code | ASCII hex bytes | Status | Normal exit | Invoice object | `facts.reason` |
| --- | --- | --- | --- | ---: | --- | --- |
| `Insufficient` | `fuel.insufficient` | `66 75 65 6c 2e 69 6e 73 75 66 66 69 63 69 65 6e 74` (17) | `out_of_fuel` | 2 | Present | Absent |
| `Bound_unavailable` | `fuel.bound_unavailable` | `66 75 65 6c 2e 62 6f 75 6e 64 5f 75 6e 61 76 61 69 6c 61 62 6c 65` (22) | `out_of_fuel` | 2 | Null | Present, exact supplied text |

**SOURCE extraction.** `check_0138.py` first binds its stdin digest to the pinned `meter.ml`. Its byte recognizer identifies the single unindented `let stop_code = function` declaration, stops at the following `let pay` declaration, and consumes every nonblank line of that bounded body. It recognizes only a single-line wildcard constructor arm with an unescaped ASCII literal. It rejects a missing or duplicate arm, a duplicate declaration, and unsupported or ambiguous syntax; the oracle comparison rejects any changed case or byte. It is intentionally a recognizer for this pinned form, not a general OCaml parser. Both lines 118–119 and literal lengths were reproduced. The forwarding expression was separately read directly at `compiler/src/run_record.ml:95`, not inferred from a string search. An internal desk cross-check of the definition, forwarding, exit caveat and fixture reachability boundary agreed.

## The 24 direct projections

**INFERENCE (finite model).** Cross the two causes with the five structural constructors and Tuple in `compiler/src/meter.mli:2–8`, and both event wrappers over the three primitives from `compiler/src/checker.mli:1`. Use the known positive Entry quote as the same synthetic `Insufficient` payload: `(A,R,T,W,total)=(0,0,0,1,1)` at `compiler/src/meter.ml:35,64–81` (also `compiler/METER.md:13`). The model derives its decimal-string members from that row, not by executing the meter. Each bound-unavailable fixture supplies the nonblank reason `synthetic bound unavailable`. A zero failed debit is a synthetic stop input, matching the fresh `pay` latch; the formatter reads that field rather than synthesizing zero.

| Input event | `facts.event` | `facts.operation` | Entry invoice compatible with current same-event quote? |
| --- | --- | --- | --- |
| Structural.Entry | entry | absent | Yes |
| Structural.Literal | literal | absent | Yes |
| Structural.Variable | variable | absent | Yes |
| Structural.Call | call | absent | Yes |
| Structural.Return | return | absent | No, free return |
| Tuple | tuple | absent | No |
| Arithmetic.Add | add | absent | No |
| Arithmetic.Sub | sub | absent | No |
| Arithmetic.Mul | mul | absent | No |
| Wrong_kind.Add | wrong-kind | add | No |
| Wrong_kind.Sub | wrong-kind | sub | No |
| Wrong_kind.Mul | wrong-kind | mul | No |

The twelve rows for each cause retained the same code, status, invoice-presence rule and reason-presence rule. In particular, arithmetic multiplication has event `mul` with no operation fact. Wrong-kind multiplication has event `wrong-kind` plus the separate `operation=mul` fact, under **both** causes (`compiler/src/run_record.ml:79–94`).

Only four `Insufficient` payloads equal their own current quotes (`compiler/src/meter.ml:34–57,64–104`). The other eight are direct formatter inputs, not stops generated by feeding that same event's current quote to `pay`. For example, even the empty tuple with total one has components `(0,1,0,0)`, not Entry's components. The natural and wrong-kind arithmetic rows all have positive argument components, unlike Entry. All twelve unavailable cases are also model-only with respect to the current quote producers, but an explicit nonblank unavailable estimate can form them at the `pay` interface. Thus **20 formatter-only cells under the current quote inputs and 4 quote-compatible synthetic cells**, none claimed as a production run. `CODES.json` contains these projected fields and the two extracted clauses; it is not a full report reconstruction.

## Executed author checks

| In-memory control | Differing code projections out of 24 | Actual result |
| --- | ---: | --- |
| Swap the two arm outputs | 24 | Literal validation and projections reject |
| Change one byte, initial `f` to `F` in `fuel.insufficient` | 12 | Literal validation and projections reject |
| Caller returns the insufficient code for both causes | 12 | Projection comparison rejects |
| Caller selects by event (unavailable for Wrong_kind, insufficient otherwise) | 12 | Projection comparison rejects |
| Remove an arm; duplicate an arm; combine constructors in an ambiguous single arm; duplicate the definition | Not modeled | All four reject at the shape check |

A single fixed event with both causes is the smallest comparison that rules out a constant or pure event-only selector that fits one observation. The fixed-cause sweep across all twelve events separately checks invariance. The spelling and swap controls mutate only byte copies in memory; the two caller controls replace only the selector in the finite projection model.

**Actual counts.** Seven source bindings matched. Each of two serial checker invocations extracted two clauses and one Entry quote, compared 24 direct cells, tried four code mutations over 96 cells, and rejected four malformed match variants. Generation wrote a 15,720-byte `CODES.json`; replay matched those bytes. These are 24 distinct baseline cells and eight distinct controls, not 48 independent observations. Across the two author invocations there were 48 baseline cell evaluations, 192 negative code cell evaluations and eight shape attempts, with zero caps. See `SOURCE-VERIFY.log` and `CHECKS.log` for clocked commands and versions.

**Reproduction.** After the separate public no-checkout clone and binding check, the line reading used `git -C public-pin cat-file blob "${PIN}:$p" | nl -ba` for the seven listed paths. With Bash `pipefail`, `GIT_NO_REPLACE_OBJECTS=1`, the same pin and a 1 GiB address-space ceiling, run:

```sh
set -o pipefail
ulimit -v 1048576
export GIT_NO_REPLACE_OBJECTS=1 LC_ALL=C
PIN=928720a550f0a51cc93b88a417163b16562f5a94
git -C public-pin cat-file blob "${PIN}:compiler/src/meter.ml" |
  python3 -B delivery/check_0138.py --check-codes delivery/CODES.json
```

The standalone standard-library checker independently enforces a 1 GiB address-space ceiling, 65,536 bytes per source/JSON read, 512 source lines, a 16-line match span, and the fixed finite cell and mutation counts. No import, repository code execution, build, existing-fixture change, or full-record comparison was needed.

**PROPOSED.** In future regression evidence, keep the exact cause spelling independent of the event field and keep wrong-kind `operation` independent of its event tag. Mark explicit unavailable inputs separately from any real quote producer. A genuine newly reached unavailable-bound producer remains unestablished here.

**NOT RUN.** Native or evaluator execution, whole suites, full report reconstruction, concrete unavailable-bound witness, prior delivery comparison, and independent review. Proposed independent reviewer: Codex T, only if availability and independence are confirmed before routing. That reviewer can read the pinned defining match and forwarding call, reconstruct the exact literal bytes and direct grid without importing author code, and check the two multiplication projections under both causes. Independence and availability were not established here; no reviewer was contacted. This settles no owner decision, installation, acceptance or open item.
