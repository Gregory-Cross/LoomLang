# SEALED — retained accounting and stops stay local in all 1,750 meter traces

**INFERENCE from executed desk evidence.** A direct transition model and a separate local-prefix calculation agreed on every payment and every fresh or retained snapshot for the frozen A/B/C panel. There were 15,750 requests, 10,150 callbacks, 2,450 first stops, and 3,150 repeats of an existing stop. Eight altered models were distinguished; two models that only change record identity were not. This is serial author evidence at one pinned revision, not a native, scheduling, atomicity, performance, or price-adoption claim.

## Sources and observation boundary

| SOURCE (at LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`) | Evidence used |
|---|---|
| `compiler/METER.md:3,9,13–17,30,38–42` | The tariff is provisional. Entry, Variable and Call each have invoice (0,0,0,1) and total 1. Return has invoice (0,0,0,0) and total 0. A failed operation has zero debit; earlier payments stand. This section states immutable accounting snapshots, callback order and terminal stops. |
| `compiler/src/meter.ml:9–22,34–39,47–52,64–81` | Accounting and failure records contain the named fields. The source selects and sums the structural invoice components. |
| `compiler/src/meter.ml:106–119,121–148` | Create makes a cell with a fresh running balance. The accessors return the running accounting or the first stop's accounting, and the option of a saved stop. Pay checks the stored state first. In Running, an insufficient known bill latches the pre-attempt balance and failed site, a free bill reaches build without a debit, and a positive affordable bill replaces accounting before build. |
| `compiler/src/meter.mli:10–14,17–30,32–34,42–44` | Public accounting/stop readings, exact structural quote and commit-before-build contract. Value and identity of a backing cell are not the observation defined by this experiment. |
| `compiler/src/meter_probe.ml:14–30,45–48,61–65,90–127` | One meter per supplied probe case, prepared estimates, accounting before and during the callback, stop retention and conservation, and later requested estimates in the trace. The probe does not run this three-meter census or keep these old observations. |

**INFERENCE (scope).** Only known structural bills and pure callbacks are exercised. Each request's failed or successful location is the pair (meter label, one-based local request number). A callback returns the unique request label and observes its meter's already committed balance. No alternative source, hidden fixture, native run, system fault, CAS race, or exception-in-callback path is implied. In a stopped state the proposed bill can already exist outside pay; the pay guard returns the first stop regardless. Recording the new issued quote does not mean the stopped meter consulted or paid it.

## Independent calculations and exact joins

**INFERENCE.** For a local sequence with costs `c[1..n]`, let `S(j) = sum(c[1..j])`, with `S(0)=0`. At local prefix length j, the failure index is the least i at or before j with `S(i) > budget`, if any. Define k as j when there is no failure, and i−1 otherwise. The observed account is then (budget, S(k), budget−S(k)). If failed, the recorded cause is `fuel.insufficient` with the invoice at i, its event and location, debit 0, and that same account. Callback labels are precisely the first k local labels. Nonnegative costs and the first-failure guard justify not testing affordability for any subsequent request. Because interleaving doesn't change either local prefix, this formula predicts both views from a global merge with no shared state. The direct model independently mutates each current state, literally captures returned records and rereads them later.

**SOURCE (new author evidence).** `SNAPSHOTS.json` contains all 1,750 ordered keys `[budgetA,budgetB,schedule]`, the 60 local history rows, the first-difference array of each altered model in the same key order, and minimum field-level witnesses. At any boundary through the eighth request, count A and B letters already sent to join each local prefix. At C creation, A and B are still at prefix 4 and C uses A's starting budget at prefix 0; after C Entry, C is at prefix 1. The initial boundary is joint A/B creation before any request. At each boundary the model reads the live meters, saves their accounting/stop pair, and then reads all saved pairs, including the newly captured ones. For A/B boundaries 0–8 that is twice the sum from 1 to 9 (90); C creation adds 21, and C Entry adds 24. One saved-pair inspection is one meter's accounting plus stop option, not a payment. Comparisons of quotes, pay results, callback counts and fresh views are separate.

| Executed baseline, all agreeing | Count |
|---|---:|
| Complete A/B merges × budget pairs | 70 × 25 = 1,750 |
| Requests by A / B / C | 7,000 / 7,000 / 1,750 |
| Callbacks by A / B / C | 4,200 / 4,550 / 1,400 |
| First stops by A / B / C | 1,050 / 1,050 / 350 |
| Existing stop returned to a later request | 3,150 |
| Free request succeeded at running balance zero | 700 |
| Free request returned an existing stop, without callback | 1,050 |
| Fresh meter observations / retained pair inspections | 42,000 / 236,250 |
| Per-trace maximum requests / retained inspections | 9 / 135 |
| Altered-model trace comparisons (including two equal controls) | 17,500 |

**INFERENCE.** At A budget 2, the first two A requests debit 1 each and leave Running at (2,2,0). A3 Return is a free success; it calls the callback with (2,2,0) and returns A3. At A budget 1, A1 pays, A2 Variable stops at (1,1,0) with zero attempted debit, and A3 Return returns A2's exact failure. A zero numerical balance alone does not distinguish these states. With both budgets zero and merge prefix AB, A1 and B1 independently fail with different locations and events (Entry at A1, Call at B1) even though their numeric accounts are equal. If C is created with budget 0, it has no stop at creation, then C1 reports its own Entry stop. None of these events overwrites an earlier retained observation.

## Deliberate changes and first observations

**SOURCE (new author evidence).** The table's first witness is the earliest boundary that distinguishes the altered model, with ties broken by budget A, budget B and lexical complete merge. A prefix is shown only for the boundary at issue; full keys and both observations are exported. A/B prefix empty means immediately after their creation. For C creation, eight requests have already been sent, not nine.

| Altered rule (each in isolation) | Traces with any difference | Earliest distinction and why |
|---|---:|---|
| Shared A/B cell | 1,750 | (0,1), empty prefix: A is read at B's initial budget. With equal budgets this hides until the first payment or latch. |
| Write through a saved balance | 1,680 | (0,1), prefix B: fresh B correctly shows (1,1,0) but its retained initial balance has changed from (1,0,1). Retained-only difference. |
| Leaked first stop | 1,470 | (0,0), prefix AB: B1 must report its own Call failure, not A1's Entry failure. |
| Global callback suppression after a stop | 1,378 | (0,1), prefix AB: B1 still debits one, but the wrong model suppresses callback B1 and its pure label. Balances and stops alone miss all of these traces. |
| Capture getter rather than value | 1,750 | (0,0), prefix A: initial A still has zero budget, but rereading the captured getter claims it had already stopped. Retained-only difference, unlike an alias that only mutates a paid balance. |
| Charge Return | 1,750 | (0,0), prefix BB: the newly issued quote changes, although B2 still returns B1's existing failure. On (0,1), prefix BB, the pay result also changes: only the original permits free B2 after B1 exhausts the budget. The pay-result channel detects 1,610 traces separately. |
| Replace an existing stop by the latest failure | 1,120 | (0,0), prefix AA: A2 reports new event/location instead of retaining A1's Entry failure. |
| Reset other cells when C is created | 1,750 | (0,0), after AAAABBBB then C creation: A now looks Running although its first stop must still be latched. C has not yet made a request. |
| Copy accounting and stop records at save time | 0 | Same mathematical contents at all boundaries. |
| Replace accounting with an equal record on free success | 0 | Same mathematical contents, callbacks and stop across every trace. |

**INFERENCE.** The eight differing alternatives are countermodels to particular observation claims, not native defects. On this roster one-mutable-container and lazy-getter interpretations can both evade a check of fresh views; the zero-budget latch separates them with no debit. Conversely global suppression is visible through payment/callback results without any debit mismatch. Two copies with equal contents can have different host identities or allocation behavior, but those facts are outside this projection. The last two rows are each equivalent to baseline throughout this bounded panel, and hence to each other on it.

**PROPOSED.** If the team wants a later independent native probe, retain one fresh balance before a positive debit, one initial stop option just before a budget-zero latch, and one latched failure before C creation; compare the second read of the originals with a fresh read. Also give an affordable request to B after A fails to distinguish balance-only from callback evidence. Keep these requests separate from any probe of real concurrency or physical storage, which needs a different specification and observation surface.

## Reproduce and limits

**SOURCE (new author evidence).** From this delivery directory, with Python 3.12.16 and a 1 GiB virtual-memory ceiling: `ulimit -v 1048576; python3 -B check_snapshots.py --verify SNAPSHOTS.json; python3 -B audit_snapshots.py SNAPSHOTS.json`. The standalone replay checks each fresh view, each saved-pair reread and each callback/stop against the formula. The separate export auditor derives the same counts from manually tabulated prefix lengths, independently enumerates merges by bit masks, and checks all 17,500 first-stage labels and minimum witnesses/control absences. `PREDICTIONS.md` is the frozen pre-run panel; `RUN_LOG.txt` retains execution outcomes, including the initial serialization-order check and corrected exact byte replay. The observed limits (9 requests, 135 retained-pair inspections per trace per model, 10 variants) are below or at the permitted bounds (9, 256, 12). No scenario is capped or missing. Root's independent packet verification, any external review and any installed claim remain separate.
