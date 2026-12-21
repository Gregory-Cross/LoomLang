# 0152 · Meter reservation retry

**SEALED, bounded author evidence.** All **936** complete labelled shuffles of
the **75** specified two-request scenarios agree with the independent
balance-and-stop specification in an allowed serial order. The source-derived
authorization order also agrees in every history. There were **516** lost
replacement attempts, **90** paid callbacks and **24** free callbacks that
legitimately ran after a stop, and no baseline mismatches, caps, missing
selections or discarded equivalent histories. Six altered rules were
distinguished; three were equivalent under the stated observations.

## Source and scope

**SOURCE.** Public LoomLang pin
`928720a550f0a51cc93b88a417163b16562f5a94`. Four listed blobs were verified
by SHA-256 at this exact commit; see `INPUT_BINDINGS.json` and
`VERIFY-INPUTS.log`. The only technical source was those blobs. Other
path names appearing in them were not opened or followed.

- `compiler/METER.md` lines 3, 9, 13–17, 22 and 28–42: provisional
  invoice, payment before construction, exact balance, two stop causes,
  retained earlier debits and first stop. Prices are **not owner-adopted**.
- `compiler/src/meter.ml` lines 32–45, 64–81 and 99–104: table, total
  and structural/tuple quotes. Lines 106–119 define the state, creation,
  snapshots and stop codes. The payload is lines 13–22.
- `compiler/src/meter.ml` lines 121–148: atomic read at 125; direct
  stopped read at 127; stop proposal, conditional replacement and retry
  at 129–132; unavailable reason check at 134–136; known affordability
  and free branch at 137–140; paid update, conditional replacement and
  retry at 141–144; callback only after successful reserve at 146–148.
- `compiler/src/meter.mli` lines 10–29 and 42–44: public estimates and
  observations, commit-or-latch boundary, exception standing.
  `compiler/src/meter_probe.ml` lines 58–74 and 90–125 provide source
  precedent for explicitly supplied estimates, a counted callback,
  accounting and retained stopped payload. Its fixture runner is serial
  and was **not invoked**. The model does not use its values or files.

**INFERENCE.** The exact table for this experiment is below. We choose the
same `Arithmetic Add` event for both artificial unavailable requests and
distinct nonblank reason text per caller. This tests retention, not whether
any current quotation function actually yields an unavailable bound
(`METER.md` lines 34 and 42; `meter.mli` lines 32–36). A/B have distinct
locations even for identical kinds. C is a third location, only used in
the quiescent postlude.

| Selection | Event | Invoice (A, R, T, W) | Total |
|---|---|---|---:|
| Entry | Structural Entry | (0,0,0,1) | 1 |
| Literal | Structural Literal | (0,0,0,1) | 1 |
| Return | Structural Return | (0,0,0,0) | 0 |
| Empty Tuple | Tuple | (0,1,0,0), since width = field sum = 0 | 1 |
| Unavailable | Arithmetic Add, artificial estimate | No invoice; label-specific reason | — |

The model assumes atomic reads and atomic conditional replacement, no
spurious failure, fresh states on winning replacement, immutable quotes,
and one nonthrowing, nonreentrant counter callback per authorization.
The callback returns its own incremented counter token; the checker, not
the callback, logs meter snapshots. `pay` passes the bill to `build`,
not a frozen accounting argument. A snapshot at callback time can be
later than the authorization. A counter in this model does not construct
a Loom value. Nothing is claimed about a Loom sort, theory or carrier.

## Transition, serial witness and bounds

**INFERENCE.** Initial state is `Running(budget, used=0, remaining=budget)`.
One enabled local step is a read/decision, a conditional replacement
attempt, or a callback:

| Read sees | Next local action | Meter and result |
|---|---|---|
| Stopped | Finish immediately | Return exact first stop, not the current caller's unused estimate |
| Running + unavailable | Propose stop against the read state | Winning compare latches cause/reason, event, location, prior accounting and zero failed-operation debit. Losing compare restarts the read. |
| Running + unaffordable known invoice | Propose stop against the read state | Same as above but retain the full component invoice and insufficient cause |
| Running + affordable zero | Schedule callback | No replacement; authorization is this read |
| Running + affordable positive | Propose exact debit against the read state | Winning compare moves full total from remaining to used and schedules callback. A loss changes nothing and restarts at a read. |

A callback already authorized by a paid compare or free read is not
conditioned on the meter still being Running. It completes that caller;
a newly started read after a stop does not authorize a callback.

**INFERENCE.** A request can lose a compare only because the *other*
request has successfully changed the read state after its read. That
other request can never compare again after a winning replacement, and
no request enters a compare after its own authorization except in the
explicit altered models. Once the loser re-reads, there is no intervening
writer left. Thus at most one loss per request, and at most one across the
whole pair. The nonloser has at most 3 local steps; the loser at most 5,
including re-read, new attempt and callback. This gives 8 pair steps and
at most 10 including the postlude. Enumeration enforces 10 steps per
pair history and 4,096 complete histories per scenario; no limit was
reached. Only feasible complete shuffles are counted, not idle waiting
or infinite scheduling.

**INFERENCE.** The standalone checker branches on A/B when each next
step is enabled, without selecting a preferred timing or taking a
quotient. It separately evaluates both complete serial orders using
a balance-and-stop specification without replacement, retry, timing or
fixture-table machinery. It compares both labelled results, counters,
exact final accounting/latch and a final free C result/account, excluding
the model-specific state versions. The first read is invocation for the
nonoverlap check; the returned error or completed callback is its
response. If one finishes before the other starts, only that order is
allowed. Otherwise both are checked. The checker additionally requires
agreement at the actual logical boundaries: paid and stop replacement
wins, free Running reads and later stopped reads. Callback order is
recorded separately, not substituted for that witness.

The independent boundary audit checks nonnegative exact totals and the
sum of successful charges, no meter change on a failed compare, fresh and
current snapshots on retry, exact current stop payload, persistence of
the first latch, one callback per authorized success, no callback on
error, and no callback before authorization. After both A/B finish,
C returns the saved stop without a callback if Stopped; otherwise it
calls back once at no debit. A free tail alone does not distinguish
one Running balance from another, so accounting is checked separately.

## Counts

Let P denote any **one** of Entry, Literal or Empty Tuple, R a free
Return, U an Unavailable. Entries PP, PR, PU, RR, RU, UU give scheduled
histories **per ordered A/B input**; the mirrored order has the same
count, but is enumerated separately.

| Budget | PP | PR | PU | RR | RU | UU | Total histories (25 cases) | Lost compare | Nonoverlap | C succeeds | C gets stop |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 6 | 6 | 6 | 6 | 6 | 6 | 150 | 64 | 50 | 6 | 144 |
| 1 | 22 | 10 | 14 | 6 | 6 | 6 | 366 | 208 | 50 | 66 | 300 |
| 2 | 28 | 10 | 14 | 6 | 6 | 6 | 420 | 244 | 50 | 318 | 102 |
| **Total** | | | | | | | **936** | **516** | **150** | **390** | **546** |

| Budget | Pair steps summed over histories | Tail steps | Max pair / with tail | Paid callback after stop | Free callback after stop | Reversed callback order |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 624 | 156 | 5 / 6 | 0 | 16 | 2 |
| 1 | 2,178 | 432 | 7 / 8 | 72 | 4 | 20 |
| 2 | 2,772 | 738 | 8 / 10 | 18 | 4 | 74 |
| **Total** | **5,574** | **1,326** | **8 / 10** | **90** | **24** | **96** |

**INFERENCE, checked.** As a hand check of the branching counts, two
first-proposed stoppers yield 3 histories per first winner: one
later read and two orders of the first reads before the winning stop.
For a paid first winner versus a successor that stops, the successor's
fresh two-step path gives 3 positions for the paid callback after the
debit. If the successor had already read, two initial-read orders
and four positions for the callback during the stale compare and fresh
path add 8. If the successor can still pay, its extra callback changes
these terms to 4 and 10. The independent pencil derivation was recorded
before execution in `PREDICTIONS.md`. Afterward a separate pure Python
check reconstructed the enabled word sets and signatures from local
sequence shuffles without importing or invoking the transition checker:
75 word sets, 936 schedule/signature checks, 126 representative groups
and 732 representative step checks. This is a separate author method,
not an independent reviewer verdict.

`RETRIES.json` retains every labelled schedule, grouped post-enumeration
into **126** per-scenario outcome groups with a complete representative
trace for each. No history is discarded as equivalent; grouping is
presentation only. Its `by_budget` and `scenarios` sections include
counts, serial signatures, full stop records, allowed orders and bound
standing. The 786 histories not counted as nonoverlapping overlap by the
recorded invocation/response definition.

## Hand traces

**INFERENCE, checked.** Here `d` = read proposing debit, `s` = read
proposing stop, `f` = free read, `D` = debit commit, `S` = stop
commit, `×d/×s` = failed debit/stop compare, `e` = stopped read,
and `c` = callback. The notation `A:d` means the read and decision
are one step. The table omits C from the schedule word, never from
checking.

| Control, budget, selections | A/B microsteps | What C sees |
|---|---|---|
| Lost debit race, 1, Entry/Literal | A:d, B:d, A:D, B:×d, B:s, B:S, A:c. Both initial reads see 1 remaining. B's retry sees 0 remaining, so its exact Literal invoice is refused at loc-B. | Original B insufficient stop, (used,remaining)=(1,0), no callback. |
| Retry still pays, 2, Entry/Empty Tuple | A:d, B:d, A:D, B:×d, B:d, B:D, B:c, A:c. Retry reads remaining 1, pays once; reservation A→B, callback B→A. | Running (2,0), C callback once, no new debit. |
| Competing unavailable stops, 0, U/U | A:s, B:s, A:S, B:×s, B:e. B's failed compare does not change the latch. It returns loc-A, Arithmetic Add, `synthetic-bound-A`, no invoice and zero debit; not its own reason. | Same exact A stop, (0,0), no callback. |
| Delayed paid callback, 2, Empty Tuple/U | A:d, A:D, B:s, B:S, A:c. B's latch includes the already paid unit, and A's callback is not cancelled. | B unavailable, (1,1), no callback. |
| Delayed free callback, 0, Return/U | A:f, B:s, B:S, A:c. A never replaces the state but was authorized before the stop. | The later free C is denied: B unavailable, (0,0), no callback. |
| Stop retry re-snapshots, 2, Entry/U | A:d, B:s, A:D, B:×s, B:s, B:S, A:c. B's first stop proposal has (0,2); successful retry uses (1,1). | B unavailable with refreshed (1,1), no callback. |

## Altered rules

**PROPOSED controls, checked countermodels; no source edits.** First
means shortest complete A/B history, then declared scenario order
(budget, A kind, B kind) and alphabetic A/B word. `RETRIES.json`
contains the first audit, first pair-signature and first full-signature
counterexamples where present, plus three focused altered-rule controls.
The mutated shuffles obey each countermodel's local steps and can have
different cardinalities. “Full mismatch” means no serial signature that
respects nonoverlap; “audit” also observes ordering and debit boundaries.

| Alteration | Histories | Audit / full mismatches | First distinguishing case |
|---|---:|---:|---|
| Use stale accounting after a fresh retry read | 972 | 456 / 456 | b=1, Entry/U, `ABAABBB`. B's losing stop proposal is built again from (0,1) after A paid; the retry must store (1,0). |
| Treat failed replacement as success | 780 | 360 / 360 | b=0, Entry/Entry, `ABAB`. B returns its losing stop instead of re-reading the retained A stop. Focused b=1 lost-debit control also calls back without a successful compare. |
| Run paid callback before commit | 798 | 588 / 222 | b=1, Entry/Entry, `AAABB`. A's callback precedes its authorization; final signature alone still matches. Entry/U `AABBAA` additionally calls back before later failing. |
| Use losing unavailable reason on a stopped read | 936 | 12 / 12 | b=0, U/U, `ABABB`. Only B's returned reason is substituted; A's location and stored stop keep their correct values. |
| Reopen on reading Stopped | 936 | 546 / 546 | b=0, Entry/Entry, `AABB`. B attempts a new stop and overwrites A's latch. In 390 histories the pair signature alone matches but C incorrectly gets permission. |
| Cancel an authorized callback if now Stopped | 936 | 114 / 90 | b=0, Entry/Return, `ABAB`. B previously read Running but its callback is dropped. The 24 delayed free cases could look serial if reinterpreted as reading after the stop. A paid control also catches cancellation despite a retained debit. |

Each equivalent variant was checked on all 936 traces with zero
transition or output differences (by model values):

1. Within Running, test zero before affordability. Natural remaining
   fuel cannot be smaller than zero, so both branches make the same
   decision.
2. Return a value-identical copy on a stopped read. The observed first
   payload fields and saved state are unchanged. This is not a claim
   about identity of host objects or allocation.
3. Compare Running balance contents instead of the fresh identity.
   Under this domain all successful Running replacements strictly
   decrease remaining; a stop changes the tag irreversibly; a free
   call writes nothing. No reachable earlier Running balance can
   compare equal to a later version. Reset or same-balance publication
   would break that reasoning. This is not a replacement recommendation.

Across all nine countermodels there were 8,166 complete histories
and no cap. The hand controls are selected from the baseline census;
three explicit altered controls are additional replays of synthetic
words. These are negative and equivalence controls for the evidence,
not reports of defects in the pinned implementation.

## Standing and replay

**SOURCE/INFERENCE boundary.** The OCaml text is the source of the
transition model; only the synthetic Python models and returned-byte
cross-check were run. There was no target assembly, build, host-thread
execution, real reentry, changed repository source or execution of a
probe or existing fixture. Host atomic semantics, host exceptions,
fairness, production reachability of the synthetic inputs, claims
outside the specified kind/budget model, installation, acceptance and
any policy decision remain out of scope. Unavailable controls outside
this bounded model were **NOT RUN**.

`COMMANDS.md`, `RUN.log`, `CROSSCHECK.log` and `VERIFY-INPUTS.log`
give commands, versions, execution times, limits and actual results.
`FIXTURES.json` and `PREDICTIONS.md` give the inputs and advance
predictions. Review availability has not been established or routed.
See `HANDOFF.md` for the proposed separate replay.
