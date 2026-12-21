# 0150 · Paid tuple reuse
**Verdict: PASS for the bounded synthetic models on public pin `928720a550f0a51cc93b88a417163b16562f5a94`.** All six selected predictions matched. The 4,131 generated runs agreed on every debit and semantic outcome across the three preloads. Only store insertion counts changed. The checker rejected all six requested defect types (seven variants). Two defects can hide behind the current probe projection: a direct Raw insertion on a refused tuple and a silent rollback of an earlier child. These are separating controls, not findings that the pinned compiler commits either defect.

## SOURCE · Which boundary is measured

- **Tariff and written occurrences.** `compiler/EVALUATOR.md:13,17,21–28` places entry at the definition with no path/offset; it places each expression at its starting byte and appends the zero-based written child position. It requires each field to run in order, including repeated fields. `compiler/METER.md:7–24,26,30–32,40`, `compiler/VALUES.md:26–29,86–97` and `compiler/src/meter.ml:32–45,64–81,88–104` agree on the scalar provisional quote: Entry and Variable each cost 1; Return costs 0. For a tuple with k obtained fields, the components are `(sum(parts),k+1,0,0)` and their sum is due. A natural contributes at least one bit, a tuple contributes one irrespective of contents. This is the pinned Milestone B meter, not a decision to adopt these prices or a two-account construction measure.
- **Raw vs Store setup.** `compiler/src/eval_probe.ml:63–85,92–101,109–124` creates a fresh Raw store, enables the wrapper and prepares the input through Raw. The requested preload is either nothing, `Raw.tuple [||]`, or `Raw.tuple [|argument; argument|]`. It does not call the tuple wrapper and does not debit fuel. Raw starts with builtin none (`compiler/src/value.ml:94–100`); with the input and optional one tuple, setup inventories are 2, 3 and 3. Preload `none` does not remove the builtin none value. Store's natural function is Raw's natural function; the evaluator requests the already interned input again, before Entry (`compiler/src/eval.ml:94–99`). Reader receives Store too; the wrapper itself has no phase filter. The models assume no preparatory tuple callback for this admitted, literal-free tuple-expression grammar. Actual Reader/checker behavior is **NOT RUN**; unlisted imports and source references were not followed.
- **Payment, then lookup.** `compiler/src/eval.ml:25–32,40–57,61–82,86–99` obtains each field, saves the caller's activation and position, and asks the meter about the completed field list. The meter folds the list for the sum and width. The callback restores written order and creates the array before calling `Store.tuple`. `compiler/src/meter.ml:121–148` commits the debit before calling the callback; insufficiency preserves the prior accounting, sets failed-operation debit to zero and never invokes the callback. The free return is still an event. `compiler/src/value.ml:58–92,94–114` describes equality of content and returns an existing node or adds a new one; even a hit calls the constructor and goes through lookup. A small or zero inventory delta does not measure host allocations or copies.
- **What is observed.** `compiler/src/eval_probe.ml:6–19,33–48,52–61,71–76,125–136` snapshots (used, remaining) before each wrapped Raw tuple call and the count on either side. It records `used,remaining:added:content` only for wrapped calls that complete. Content is local headers in preorder and written field order, not node identity. Rows are emitted in call order. A hit is an actual row with `added=0`; a skipped callback or unwrapped Raw request has no row. The whole projection includes result or first stop, failure invoice and debit when applicable, final fuel balances, call log and the normal-mode `-` marker. It does not contain tuple callback sites, all charge snapshots, prep counters, attempted-failed tuple observations, or the terminal inventory.

## SOURCE and INFERENCE · Original descriptors

The inventory has **115 descriptors**, not 115 runs: 107 source-only, six generator-only, and two generators with source supplied (the oracle's deep-stop case, `compiler/frames_oracle.py:159–170`). There are 113 normal and two cleanup descriptors, and only lines **85–90** of `compiler/fixtures/frames/cases.jsonl` have any preload. `FIXTURES.json` inventories all descriptor lines by ID, descriptor kind and funding metadata, and copies just the six selected descriptors in full. Funding requests are 23 exact, 23 one-less and 69 explicit.

`compiler/frames_oracle.py:99–110,116–155,216–246` independently states the requested defaults `main`, natural 4, `none`, `normal`. It computes an exact budget by an unlimited dry traversal and a one-less budget by subtracting one from the resulting debit. An explicit budget is the descriptor's integer. Inspection only: no oracle was imported or executed. Our unrestricted tariff plan replaces the dry run for these six ordinary rows; no setup callback or charge enters that total.

| Suffix of `preintern.` | Preload | Budget | Terminal | Final (used,left) | Ordered calls (balance:added:content) |
| --- | --- | ---: | --- | --- | --- |
| empty.exact | empty | 2 | `T0` | (2,0) | `2,0:0:T0` |
| empty.one-less | empty | 1 | Tuple refused, `(0,1,0,0;1)` | (1,0) | none |
| pair.exact | pair | 12 | `T2,N4,N4` | (12,0) | `12,0:0:T2,N4,N4` |
| pair.one-less | pair | 11 | Tuple refused, `(6,3,0,0;9)` | (3,8) | none |
| nested.exact | empty | 8 | `T2,T0,T0` | (8,0) | `2,6:0:T0;3,5:0:T0;8,0:1:T2,T0,T0` |
| nested.one-less | empty | 7 | Tuple refused, `(2,3,0,0;5)` | (3,4) | `2,5:0:T0;3,4:0:T0` |

Every refusal is `fuel.insufficient` at `0:[]@12`, with zero failed debit. The nested children are the distinct sites `0:[0]@18` and `0:[1]@26`. Both hit the same preloaded content but must be charged and called independently. The last exact call is fresh: empty was in setup, neither setup nor either child inserted the nested parent.

## INFERENCE · Predict and check without reusing the store's answers

The checked carrier here uses natural values and ordered immutable tuple values under assumed admission. No new sort or theory is inferred from host identity. A store-free blueprint emits expanded ASCII separately at each written occurrence, builds sites from render positions, and gives a full postorder tariff plan. The subject parses those bytes independently in the restricted grammar and computes invoices from obtained child handles. Its model uses ordered child handles for canonical lookup and runs lookup only inside the successful paid callback. The complete price plan is derived before simulating stores, and debit correctness is checked separately from insertion deltas. The observer's record formatter and the event data shape are shared author scaffolding; this is not independently implemented native evidence.

Let `w=max(1,bit_length(x))`. The complete positive-cost subsequences for E, P and N are `[1]`, `[1,1,2w+3]` and `[1,1,5]`. Compound each ordered triple by prepending Entry 1, then appending outer Tuple 7 and Return 0. Equal text at another site does not reuse its visit. The tariff-only prefix finds the first cumulative charge strictly above budget, or the return if there is none. Inductively each paid child obtains the same content across preloads; prices depend on that content and arity rather than store membership. Therefore the next balance and affordability agree even when the store chooses different handles.

For each positive cumulative debit `C`, the budget set includes `C-1,C,C+1`, with zero added and duplicates removed within each program/input only. Entry contributes three budgets, and each later positive gap contributes the lesser of its cost and three. That yields contributions 1, 5, 5 for E, P, N and 3 for the outer tuple. At each of three input widths (1, 3, 61), there are 27 ordered programs and `27*6 + 3*9*(1+5+5) = 459` funded points. The largest total is 389 (PPP, input `2^60`); its plus-one budget is 390. Admission, separate expansions, exact sites and unchanged budgets across preloads are premises and enforced in the models.

**Insertion rule checked at every attempted tuple.** On a paid request, `added=1` exactly when its full ordered content is neither in setup nor at any earlier paid tuple site. On a refused request the store count stays put and there is no probe row. An enclosing tuple is not attempted if it has an unpaid child. The store-free side predicts deltas from the set of distinct earlier **paid contents** directly, not from any of the subject's store snapshots. Thus every delta difference between preloads comes from a first occurrence of E or P already in that preload. For example, EEE/0 with budget 11 sees probe delta vectors `101,000,000,111` in its four ordered calls (none/empty/pair columns). Pair preload doesn't imply empty is loaded; N and the triple root are not preloaded in any run.

| Generated-only measure | none | empty | pair |
| --- | ---: | ---: | ---: |
| Runs | 1,377 | 1,377 | 1,377 |
| Successful meter events (including zero-cost returns) | 7,668 | 7,668 | 7,668 |
| Attempted tuple builds | 5,211 | 5,211 | 5,211 |
| Paid wrapped tuple calls | 4,239 | 4,239 | 4,239 |
| Fresh insertions during execution | 2,268 | 1,260 | 1,719 |
| Paid hits | 1,971 | 2,979 | 2,520 |
| Unpaid tuple requests; no call | 972 | 972 | 972 |

Each preload had 162 returns, 81 entry stops, 162 variable stops and 972 tuple stops. At 1,557 indexed tuple positions (across 1,107 budget points), the per-preload deltas differ; **zero** semantic or debit discrepancies arose. The compact plan and per-budget tuple trace in `REUSE.json` retain both balances and actual deltas at each attempt, and use null probe delta for a refused tuple, not 0. The first unpaid index supplies the necessary site and invoice; null unpaid index means the specified return value. Setup count plus preceding trace deltas recovers inventory on either side of any attempt. Each original row also contains its complete predicted probe projection and actual tuple attempts.

## INFERENCE · Discriminating controls

First witnesses below use descriptor file order, then the registered generated order E/P/N in each position, inputs 0/4/`2^60`, ascending budgets, and none/empty/pair. “Hidden” means the *whole* pinned probe projection is byte-identical despite the model catching a difference. These controls are not compiler defects.

| Variant | First witness and discriminator |
| --- | --- |
| Make a hit free | `empty.exact`: both return `T0`, but final and callback balance fall from (2,0) to (1,1). |
| Omit a hit callback | `empty.exact`: result and account unchanged; `2,0:0:T0` disappears. |
| Skip the second equal written expression | `nested.exact`: the second E callback at (3,5) disappears and used drops from 8 to 7. |
| Invoke the wrapped constructor before payment | `empty.exact`: unchanged final (2,0), but the logged callback balance is (1,1), not (2,0). |
| Insert through Raw before payment | An additional raw hit is already hidden in `empty.exact`. The first projected difference is `nested.exact`: outer logged delta changes 1→0 because Raw already inserted it. First hidden inventory difference is `nested.one-less`: Raw inserts N even though the root is refused; total inventory is 4 instead of 3, but the two historic E rows and the stop are unchanged. |
| Count a hit as fresh | `empty.exact`: the probe delta changes 0→1 despite no actual inventory increase and no change to balance. |
| Undo earlier children on failed parent | `EEE/0`, budget 4, no preload: the failed root leaves inventory 3 normally, 2 under rollback. The call deltas 1,0,0, stop at root with invoice 7, and final used 4 are identical in the projection. This variant had no projected difference in all 4,137 registered starts checked. |

The minimal directed hidden controls were also checked. With no preload, `def main[x]=tuple[]` at budget 1 observes the same refusal even when a premature Raw call has inserted E (inventory 2→3). Reducing the program to no tuple would remove the operation. For rollback, `def main[x]=tuple[tuple[]]` at budget 2 pays for one fresh child, then refuses its parent (invoice 3); changing the final inventory from 3 to 2 remains hidden. A childless parent cannot distinguish this rollback. Both additional starts use input 0.

**PROPOSED instrumentation:** Record the execution phase and site on every Raw tuple request, together with the meter balance and exact count before and after. Separately capture final contents/count and preserve prior paid event boundaries. A count at termination catches these net inventory differences, but not an early lookup or a transient insertion later removed; the request trace is needed for that. Add pre-admission/entry phase tags if using the Reader's shared wrapper to avoid attributing preparation to execution.

## Reproduce and scope

`PREDICTIONS.md` was time-stamped and hashed before the run. `RUN.log` records tool versions, the initial inventory-only classification correction (zero evaluations), the successful capped invocation, and a byte-for-byte replay. From this folder, no repository code needs execution:

```sh
ulimit -v 1048576
python3 -B check.py verify FIXTURES.json REUSE.json
```

To reconstruct the fixture catalog, use `python3 -B check.py inventory PINNED_CASES_JSONL FIXTURES.json` with the verified public descriptor bytes. To regenerate the trace, use `python3 -B check.py check FIXTURES.json REUSE.json` in a fresh output copy. Both successful serial passes together ran **16,586** simulated evaluations. One pass comprised 4,137 registered runs, 4,152 mutation evaluations and four additional directed model evaluations. The largest run reached 12 meter attempts and six stored values. Limits were 20,000 model evaluations, 64 events/run, 32 values/run and a 1 GiB virtual-memory ceiling; none were reached. The nine repository blobs were checked independently of the models at the exact detached public pin.

No repository scripts, native build, admission path, primitive dispatch, cleanup, memory lifetime, or performance measurements were run. This is author evidence and a separate arithmetic desk cross-check, not independent acceptance. Independent reviewer availability and independence are not verified, and independent review is **NOT RUN**. No compiler change, installation, owner decision, optimization licence or open-item closure is claimed.
