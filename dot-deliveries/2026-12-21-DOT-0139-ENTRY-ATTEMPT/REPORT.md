**Verdict: SEALED (author evidence).** At public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`, the driver forwards its entry-attempt callback through the primitive wrapper. The callback runs after input interning and before Entry payment. `started=true` therefore does not prove a debit or a body visit. All 12 hand-derived cases matched the bounded model; all five planted model differences were detected. This is a source trace and synthetic check, not an executed Loom or host-fault claim.

## Source trace

| Boundary | What the pinned source establishes |
| --- | --- |
| Driver after checking | **SOURCE.** `compiler/src/driver.ml:123–126,130–143`: the same `Store = Value.Make ()` goes to the reader and to `Execute = Eval.With_primitives (Store)`. After `Checker.check` returns `Ok admitted`, the driver stores the selected index, sets phase `evaluate`, prepares the decimal input and fresh meter, publishes `state.meter <- Some meter`, then calls `Execute.run ~on_entry_attempt:(mark_entry_attempt state) ~meter ~input admitted`. The two `let … and …` preparations (decimal input conversion versus meter creation from the converted budget) have no order assumed here; both complete before publication. |
| Optional argument, forwarding, default | **SOURCE.** `compiler/src/eval.mli:20–26,29–38` exposes the optional `(unit -> unit)` in both interfaces. The implementation is decisive: `compiler/src/eval.ml:103–114` defines `Frames = Make (Store)` and forwards `?on_entry_attempt` to `Frames.run`, installing `Arithmetic.dispatch`. At `eval.ml:34–41` the inner default is `fun () -> ()` when omitted. Supplying the callback means this no-op is not selected. The primitive dispatcher is not reached by this program. |
| Publication versus entry attempt | **SOURCE.** `compiler/src/eval.ml:94–100`: `Store.natural input` and `Checker.entry_index program` prepare the argument carrier value and selected index. No relative order between these two independent preparations is assumed. The entry site is formed after both; then the callback is called with `()`, then the structural Entry charge is attempted. At `compiler/src/run_record.ml:41–59,120–121`, the state begins with `entry_attempted=false`. Partial application `mark_entry_attempt state` supplies a function; only invoking its body sets the latch to true. That latch, not the meter state's paid status, supplies `started`. |
| Entry reservation and body | **SOURCE.** `compiler/src/meter.ml:32–39,47–51,64–81,109–112,121–148`: Entry and Variable each quote `A/R/T/W = 0/0/0/1`; Return quotes all zero. A fresh published meter has `used=0,remaining=budget`. `pay` tests the whole invoice; an insufficient reservation stops with zero failed-operation debit and the original balance, a positive affordable cost updates both amounts, and zero cost does not update the balance. `compiler/src/eval.ml:23,39–57,77–82,97–100`: Entry must succeed before `enter` forms the activation and first body visit. `Local_slot 0` then attempts Variable before delivering the bound argument. Return checks the zero invoice before delivering to the empty stack. The meter's no-op structural build callback is not the driver's entry-attempt callback. |
| Outcomes and locations | **SOURCE.** `compiler/src/eval.ml:25–27,42–49,94–100` puts Entry at definition 0 with neither expression path nor source offset and the body at root path `[]` with its span's start. `compiler/src/reader.ml:109–112,210–213,221–228,254–267` uses zero-based bytes and the reference word's span; the final `x` in the exact ASCII spelling `def f[x]=x` is byte 9. Admission to `Local_slot 0` at that span is a case premise, not a reproduced checker result. `compiler/src/run_record.ml:38–39,67–73,75–106,120–125` maps the meter stop, records its invoice and failed debit, and reads the published meter for accounting. `compiler/src/driver.ml:76–83,110–114,135–143,149–154` catches an `Out_of_memory` escaping evaluation as a tool error under the current phase. `compiler/src/reader.ml:32–49` supplies `tool.host_memory`; the reader's own phase wrapper (`57–64,272–288`) does not enclose `Execute.run`. The inner evaluator catches only `Exhausted`, not `Out_of_memory`. |

**SOURCE standing.** `compiler/EVALUATOR.md:1–3,7–26` describes the admitted unary model and labels the charges and rules provisional. This audit uses the pinned scalar ARTW meter, not a paired work/construction meter, and does not establish a new Loom sort, theory, price, or owner decision.

## Hand derivation and 12 cases

**INFERENCE.** Assume admission has succeeded, there is exactly one definition `def f[x]=x`, entry index is 0, input is natural 7, and reporting succeeds. Apart from one selected hypothetical interruption, preparation and the stated event operations succeed. The three cuts are:

1. `intern`: during `Store.natural input` at `eval.ml:94`. Publication already happened. Index lookup in the same preparation group may or may not have happened; no callback or charge has happened.
2. `notified`: after the callback returns at `eval.ml:97` and before attempting `structural entry Meter.Entry` at `98`. The latch is set; no fuel has been reserved or spent.
3. `post-entry`: just after the successfully paid structural Entry operation at `eval.ml:98`, before `enter` at `99`. In this selected gap there is no body visit, and the one paid unit stands. An earlier Entry stop makes this cut unreachable, not a late report of a host fault.

On a normal run, budget 0 stops at Entry before `enter`; budget 1 pays Entry, visits the root, and stops on Variable; budget 2 pays both, checks the zero Return, and returns the obtained 7. At either fuel stop the failed-operation debit is 0. At a host cut the meter has no typed `Meter.stop` for that cut, so there is no failure invoice, failed-event site, or failed-operation debit fact to report. All three selected cuts are in driver phase `evaluate`. The distinction is observable even with budget 0: `B0-normal` and `B0-notified-OOM` both have `started=true` and `used=0`, but the former is a fuel stop and the latter a host tool error.

| Case | Cut reached? | Driver callback count | `started` | Budget / used / remaining | First failure or returned carrier value | Host phase |
| --- | --- | ---: | --- | --- | --- | --- |
| B0-normal | none | 1 | true | 0 / 0 / 0 | `fuel.insufficient`, Entry | n/a |
| B0-intern-OOM | yes | 0 | false | 0 / 0 / 0 | `tool.host_memory` | `evaluate` |
| B0-notified-OOM | yes | 1 | true | 0 / 0 / 0 | `tool.host_memory` | `evaluate` |
| B0-post-entry-OOM | **no** | 1 | true | 0 / 0 / 0 | `fuel.insufficient`, Entry | n/a |
| B1-normal | none | 1 | true | 1 / 1 / 0 | `fuel.insufficient`, Variable at body root | n/a |
| B1-intern-OOM | yes | 0 | false | 1 / 0 / 1 | `tool.host_memory` | `evaluate` |
| B1-notified-OOM | yes | 1 | true | 1 / 0 / 1 | `tool.host_memory` | `evaluate` |
| B1-post-entry-OOM | yes | 1 | true | 1 / 1 / 0 | `tool.host_memory` | `evaluate` |
| B2-normal | none | 1 | true | 2 / 2 / 0 | returns natural 7 | n/a |
| B2-intern-OOM | yes | 0 | false | 2 / 0 / 2 | `tool.host_memory` | `evaluate` |
| B2-notified-OOM | yes | 1 | true | 2 / 0 / 2 | `tool.host_memory` | `evaluate` |
| B2-post-entry-OOM | yes | 1 | true | 2 / 1 / 1 | `tool.host_memory` | `evaluate` |

`ENTRY.json` is a synthetic fixture, not captured driver JSON. It contains the fixed hand-derived start, 12 predictions, boundary prefixes, and the five predicted witness deltas. Its hash was recorded before writing or running the transition model (`logs/02-predictions.log`). `entry-prepared` collapses the completed interning/lookup group and entry site construction; the model deliberately does not decide their independent internal order. The selected cuts do not model effects inside `Store.natural`, failures during meter publication or within reservation, or failures after evaluation. `callback_count` counts calls to the **driver-supplied** body only; it is not a report field and does not count the inner no-op or structural `build` calls.

## Executed finite checks

**INFERENCE supported by author checks.** `check_entry.py` implements transitions derived from the code above without consulting expected rows. A separate comparison checks typed observations and the ordered prefixes against `ENTRY.json`. Every transition checks bounded nonnegative balances, conservation and agreement with the positive debit ledger; that ledger can contain Entry and then Variable once each, never a paid Return or an artificial host-fault debit. Healthy fuel stops additionally require an actual shortfall and zero failed-operation debit. The injected alternatives are only synthetic model branches, not repository changes or host failures.

| Synthetic mutation | Witness | Expected and observed separation |
| --- | --- | --- |
| Drop forwarding | `B2-normal` | the default no-op replaces the driver callback: count `1→0`, `started true→false`; still returns 7 |
| Notify too early (before interning) | `B0-intern-OOM` | count `0→1`, `started false→true`; still gives a host tool error with no debit |
| Notify only after successful Entry payment | `B0-normal` | count `1→0`, `started true→false`; genuine Entry refusal remains |
| Notify twice | `B0-normal` | count `1→2`; the Boolean and all other modeled public fields stay equal |
| Classify a host failure as exhaustion | `B2-notified-OOM` | falsely produces an Entry `fuel.insufficient` even with 2 remaining and a fee of 1; the real model gives `tool.host_memory` with phase `evaluate` and no fuel stop |

The narrower early/late witnesses are important: without an interning interruption, moving the notification before interning can leave all final fields equal. At a budget with an affordable Entry, notifying just after instead of just before it can likewise leave normal final fields equal. A Boolean-only check cannot detect duplication in the shown witness. The smallest tested refutation of `started` meaning “Entry paid” is `B0-normal`: a true latch, an Entry shortfall, and no body visit or debit.

**Actual results.** Seven exact public files matched their supplied SHA-256 digests. `12/12` baseline cases and `5/5` model mutation witnesses passed. The 17 serial model runs took 69 transitions total (48 baseline, 21 mutation); the longest took 8 of the permitted 16. `CAPPED=0`. Baseline totals: 8 host errors, 2 Entry stops, 1 Variable stop, 1 return; 8 of 9 requested cuts were reached, with the other cut blocked by Entry. There were four Entry and one Variable positive debits across the independent starts, one zero-cost Return boundary, and no paid units attributed to notification or host failure. There were three baseline observations of callback count 0 and nine of count 1.

Run from this directory:

```sh
LC_ALL=C timeout 10s prlimit --as=1073741824:1073741824 -- python3 -I -S -B check_entry.py ENTRY.json
```

The checker enforces a 16 KiB fixture-read bound and the 16-step per-run cap. It was run with Python 3.12.16, util-linux `prlimit` 2.41.5, GNU `timeout` 9.7 and a hard and soft 1 GiB address-space ceiling. Git 2.56.1 fetched the exact public commit into a separate no-checkout repository; only the seven named blobs were extracted. Commands, versions, clocked output and hashes are in `logs/01-public-inputs.log`, `logs/02-predictions.log` and `logs/03-check.log`.

**NOT RUN.** Native or repository/compiler execution, actual allocation faults, production callback instrumentation, serialized report tests, recursive calls, graphical display verification, and independent review were not run. No billing policy, fault-rate or implementation-wide claim follows. Independent review has not been routed or confirmed.

**PROPOSED.** Keep the meaning of the `started` observation at the attempt boundary. In future conformance work that needs multiplicity, require separate count evidence instead of trying to extract it from the Boolean. An independent review should derive the twelve states from the pinned source and check the delivered bytes without executing the author checker.
