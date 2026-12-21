# 0127: Nested payment

**PASS, bounded author desk evidence.** For the four selected, serial calls to the public Meter API, the pinned source puts payment before callback entry. The marker does not roll anything back: a successful nested charge remains spent, and a nested refusal remains the first stop. A later free return calls its callback only on the still-running meter. The two Python models agreed on all 27 observations per model. **OCaml, the existing binary probe, and evaluator reachability: NOT RUN.** No concurrency, runtime qualification, tariff adoption, installation, or open-item closure is inferred.

## Source and scope

**SOURCE:** LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`, four public blob digests verified in `INPUT-CHECK.log`. `compiler/METER.md:3,9,17–20,28–34,38–42` documents the provisional unit-weight charge, prospective full payment, zero debit and no construction/lookup on refusal, earlier payments standing, conservation, and the proposed callback/terminal-stop contract. `compiler/src/meter.mli:10–23,25–44` defines the bill, the two causes, the snapshot fields and the pay interface; its contract explicitly retains the debit when the callback raises. Bills and invoices have private constructors. `Unavailable` is exposed as an estimate variant; this is not a claim that a regular quotation produces it.

| Boundary | SOURCE: `compiler/src/meter.ml` | INFERENCE in the selected serial call |
| --- | --- | --- |
| Quotation | 34–44 and 47–57 select the rows; 64–81 computes components and returns `Known`; 83–86 rejects zero widths then quotes. | Sub and Add can be quoted at positive bit widths with no Loom result built. Dimensional accounting is a single total here, not a pair of separate balances. |
| Create and read | 106–115: `Running` initially has `(budget,0,budget)`; `accounting` selects live or stored accounting; `stopped` is `None` or the saved payload. | A nested callback observes the latest debited account. Once stopped, both getters expose the first stop or its accounting, even after the outer marker. |
| Reserve a running estimate | 124–139: read current state; for `Unavailable`, reject trim-empty reason, otherwise latch with the original reason; for a short `Known`, latch the full insufficient invoice. Line 130 records the event, supplied location, zero failed debit, and the pre-attempt account. | Add at `inner` latches at its own location, not the outer callback's. The valid unavailable estimate stops even with the five units that would cover the selected Add invoice. It has no invoice. |
| Commit known work / zero-cost permission | 137–145: compare remaining with invoice total. At 140 a covered zero cost returns `Ok bill` without a replacement state; 142–144 updates used and remaining and installs the running state before returning `Ok bill`. | Exactly enough fuel is affordable. In the exact-fit case Sub commits 4 before its callback and Add commits 5 before its callback. The later Return is allowed even with zero left. |
| Build and raise | 146–148: a failed reserve returns `Error stop`; otherwise `Ok (build bill)` evaluates the callback. There is no enclosing handler, return-time commit, or rollback in this function. | The marker exits the outer `pay` before an `Ok` result is formed, leaving the state produced by its callback in place. No call to `build` occurs on the failure arm. |
| Already stopped | 124–131: line 127 returns the saved stop before looking at the incoming estimate, location or callback; line 147 propagates it. Codes are 117–119. | The free Return cannot erase, relocate or debit the old stop and does not invoke a continuation when stopped. The unchanged snapshot is a consequence of the serial branch, not a concurrent scheduling claim. |

**SOURCE, contrast with the existing probe:** `compiler/src/meter_probe.ml:58–87` prepares each top-level step, including known widths and a synthetic unavailable option. It obtains fixture operands before the snapshot and tests at 90–95 whether quotation itself changes store inventory or accounting. The callback at 96–102 counts entry and observes accounting; if planted, `Callback_fault` raises **before** its single construction. The step itself catches that marker at 103–119, checks zero callbacks and no added interned nodes on refusal, and checks the saved location, cause code and accounting at 112–116 (not the saved payload field by field). Lines 120–127 check conservation and run the top-level steps with `List.mapi`; the callback does not call `pay` again. A serial sequence with a fault is not evidence of a nested reservation under an active outer callback. No compiled probe was run, and no referenced capture or existing fixture was opened.

**INFERENCE, direct API only:** A caller can close over the same meter in a callback and make the second `pay` request; the interface has no callback token, separate nested meter requirement or evaluator restriction (`meter.mli:25–30,42–44`). The three locations here are literal labels on a single location carrier. The marker is a private callback signal in this scenario, not a Loom value or a meter error cause. Nothing here grants a Loom program a way to raise it. The four allowed files do not establish a nested call reached by a Loom program, or a genuine unavailable-bound producer in the evaluator. The latter trial uses a deliberately synthetic nonblank reason; current B quotation functions return known invoices (`METER.md:34,42`, `meter.mli:32–40`). Reading the source does not test the imported exact-natural operations, atomic implementation, tool-exception classification, or source-to-evaluator trace.

## Selected quotations and scenario

**SOURCE** for the tariffs: `METER.md:9,17–19` and `meter.ml:39–41,53–54,64–86`. Use overlapping bit widths but different event/invoice payloads so substituting the enclosing quote for the inner quote is observable. Widths 1 and 1 are feasible for already obtained naturals; the test needs no value store or arithmetic result.

| At | Direct estimate | A | R | T | W | Total |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `outer` | `Meter.natural_bits Checker.Sub ~left:1 ~right:1` | 2 | 1 | 0 | 1 | **P = 4** |
| `inner` | `Meter.natural_bits Checker.Add ~left:1 ~right:1` | 2 | 2 | 0 | 1 | **Q = 5** |
| `inner` (alternate) | `Unavailable {event=Arithmetic Add; reason="synthetic missing safe bound for inner add"}` | absent | absent | absent | absent | absent |
| `later` | `Meter.structural Return` | 0 | 0 | 0 | 0 | 0 |

**PROPOSED fixture:** Use a fresh meter for each budget: 8 (`P+Q-1`), 9 (`P+Q`), 9 (`P+Q` with alternate estimate), and 3 (`P-1`). On every entered outer callback, snapshot accounting and stopped state, request inner on that meter, record the inner result and raise that fixture's unique marker. Outside `pay`, catch only that marker and read the meter. Then request the free Return with a counting callback. An allowed inner callback returns the synthetic token `inner-ok`; an allowed later callback returns `later-ok`. The counts refer to callback entries, not numbers of logical cells or evaluator steps. No inner request is made if outer refuses.

## Results

**INFERENCE, reproduced in both desk paths.** Accounts are `(budget,used,remaining)`. `Raised` below is the outer caller's catch of the exact fixture marker; it is not an API `result`. At `outer.raise`, the account and stop are the same as at the inner outcome and at the outer catch. The later request starts in that same state. `RESULTS.json` lists all snapshots, bills passed into the entered callbacks, per-observation callback and marker counts, stops and results.

| Fixture and marker | Fresh | Outer callback | Inner callback | Inner outcome and account | Outer outcome and account | Later callback | Later outcome and final account | Outer/inner/later counts; marker raised/caught |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| inner-insufficient; `marker-inner-insufficient` | (8,0,8) | (8,4,4) | not invoked | Error I; (8,4,4) | Raised; (8,4,4) | not invoked | Error I; (8,4,4) | 1/0/0; 1/1 |
| inner-success; `marker-inner-success` | (9,0,9) | (9,4,5) | (9,9,0) | Ok `inner-ok`; (9,9,0) | Raised; (9,9,0) | (9,9,0) | Ok `later-ok`; (9,9,0) | 1/1/1; 1/1 |
| inner-unavailable; `marker-inner-unavailable` | (9,0,9) | (9,4,5) | not invoked | Error U; (9,4,5) | Raised; (9,4,5) | not invoked | Error U; (9,4,5) | 1/0/0; 1/1 |
| outer-refusal; `marker-outer-refusal` (not raised) | (3,0,3) | not invoked | not invoked | not attempted | Error O; (3,0,3) | not invoked | Error O; (3,0,3) | 0/0/0; 0/0 |

Stop payloads below state every `stop` field, including the exact cause; display code is derived via `stop_code`. Both returned occurrences of I, U or O in the preceding table carry that payload. `stopped` is `None` before the latch and the saved payload thereafter; it stays `None` throughout inner-success.

| Stop | Cause and derived code | Failed event | At | Failed operation debit | Stored accounting |
| --- | --- | --- | --- | ---: | --- |
| I | `Insufficient {a=2;r=2;t=0;w=1;total=5}` (`fuel.insufficient`) | `Arithmetic Add` | `inner` | 0 | (8,4,4) |
| U | `Bound_unavailable "synthetic missing safe bound for inner add"` (`fuel.bound_unavailable`); invoice absent | `Arithmetic Add` | `inner` | 0 | (9,4,5) |
| O | `Insufficient {a=2;r=1;t=0;w=1;total=4}` (`fuel.insufficient`) | `Arithmetic Sub` | `outer` | 0 | (3,0,3) |

## Check and smallest separating observations

**INFERENCE from the checker run, not an OCaml measurement.** A mutable branch transcription has nested Python callbacks and captures the meter after each step. The other model uses a running remaining balance or a fixed first-stop payload and an explicit event script. It computes the selected tariff independently and neither calls nor runs the callback model. They share fixture selectors, the output schema and the observation bound, not a rule implementation. Compare the full ordered record including all five stop fields and all invoice fields, not only final balances or syntax of causes. The separate hand cross-check in the author team computed the payments, stop fields, and marker/callback totals directly from the pinned lines without author checker code; its results agreed. This does not stand in for the separate delivery reviewer.

- `4/4` full traces agreed, with sizes `7,9,7,4` (27 observations per model). Every baseline observation satisfied the exact budget and `used+remaining=budget`; only paid callback entries increased used. There were three newly latched refusals and three repeated error returns, with failed-operation debit zero and exact first-stop preservation in all three stopped traces.
- Of 12 serial control runs (3 planted changes × 4 fixtures), 8 exposed the predicted difference and 4 showed the expected unchanged result when the mutation was not reached. They had 87 observations total; no trace exceeded 9, below the cap of 16. No `CAPPED` result. The fixtures are fixed selections, not a generated search.

| Planted behavior in the desk transcription | First difference and smallest witness here |
| --- | --- |
| Revert to the accounting before the outer request on marker | In inner-success, observation 6 `outer.outcome.accounting.used` would read 0 instead of 9; there is no intervening stop to explain it. Undoing just one successful payment also disagrees with 9. Inner-insufficient and unavailable first differ at observation 5 (`used=0` instead of 4). |
| Replace only the location in the returned stop, leaving the saved stop/account identical | On either inner stop, `later.outcome.result.stop.at` at observation 7 becomes `later` instead of `inner`; outer-refusal has the same discrepancy at observation 4 with expected `outer`. Comparing just the stop getter or code misses this planted error. |
| Invoke a callback after latching a newly refused known payment | Inner-insufficient observation 3 is unexpectedly `inner.enter` instead of `inner.outcome`; its inner count increments even if the original stop is still returned. Outer-refusal observation 2 is unexpectedly `outer.enter` instead of `outer.outcome`. The unavailable case does not carry a bill and is not a selected trigger for this mutation. |

**PROPOSED next check (not an adopted change):** If native testing is later allowed, put the exact-fit/inner-refusal pair into a direct Meter API test that captures the complete returned stop separately from `stopped`. Identify an evaluator path with nested payment before claiming this test covers evaluator behavior. No change to pricing, compiler, evaluator or published fixtures is proposed as a finding.

## Replay records

`FIXTURES.json` and `PREDICTIONS.md` were sealed before the first checker run; matching digests and UTC times are in `PREDICTION-LOCK.log` and `RUN.log`. `COMMANDS.md` gives reproduction commands. Python 3.12.16 standard library, Git 2.56.1 and GNU sha256sum 9.7 were recorded. The serial checker enforced one GiB of virtual address space and a 4,096-byte fixture cap, in addition to 16 observations per trace. No OCaml/compiler module, binary probe, source edit, or fixture change was used.
