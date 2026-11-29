# Counted loop · fixed trial inputs

A *start* fixes the resolved program and its definition order, supplied input map, grants, schedule and selection. Run ordinary then linked-exact on separate identical starts. Use the [loop](LOOP.md) and [turn](TURN.md) rules and the [scoped operations](CASES-LOOP.md#operations) and [record contract](CASES-LOOP.md#record-contract) below.

## L13 · Common state

Use build B0, admission state A0, canonical descriptor K0, hash descriptor H0, and paired meter M0 at export b. A single serial root supplies the work and construction grants. W and C are required and have no defaults. Inputs and program literals are exact naturals. Each call here has one argument. The schedule is supplied per start. The entry `none` in the intervention column schedules no external interruption.

The initial committed debit and outstanding hold are both (0,0). The committed prefix, request/trail prefix, holdings and memo map are empty. The definitions are unmarked and optional reuse is off. Identities and bindings are scoped to the start. Admission and the starting pool are outside execution.

## L14 · Complete lookup maps

Each offered handle resolves through the specified complete map to a starting-pool reference. A program literal names a pooled reference directly. Reuse of a printed identifier in another start makes no cross-start identity assertion.

| Pool reference | Kind | Exact value | Validated input width |
|---|---|---:|---:|
| v0 | natural | 0 | 1 |
| v1 | natural | 1 | 1 |
| v2 | natural | 2 | 2 |
| v3 | natural | 3 | 2 |
| v4 | natural | 5 | 3 |
| v5 | natural | 7 | 3 |

| A0 map | Complete handle-to-pool map |
|---|---|
| A01 | `{"h0":"v0"}` |
| A02 | `{"h0":"v1"}` |
| A03 | `{"h0":"v2"}` |
| A04 | `{"h0":"v3"}` |
| A05 | `{"h0":"v4"}` |
| A06 | `{}` |

## L15 · Resolved programs

Each program and definition map below is complete. Begin with entry d0, at event d0.entry, visit 1, then evaluate the entry definition’s root. Use the supplied definition order. Any syntactic certificate comparison uses that order and requires a called definition to occur earlier than its caller. Execution consumes no certificate. A local node names its resolved binder. A literal names its pooled reference. A call names a definition and an ordered list of argument sites. A prim node names its operation and ordered operands. The label `sub` denotes truncated subtraction. A tuple node lists its field sites in order. A for node lists its bound, seed and body sites, in that order. At loop dK.nZ the body binds dK.nZ.x and dK.nZ.y. Its turn site is dK.nZ.turn. Child site names belong to their enclosing definition. Parameter positions follow declaration order.

| Program | Entry | Definition | Parameters | Root | Site map |
|---|---|---|---|---|---|
| P01 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["literal","v0"],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |
| P02 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["tuple",[]],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |
| P03 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"]}` |
| P04 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["prim","sub",["n6","n7"]],"n2":["literal","v5"],"n3":["prim","add",["n4","n5"]],"n4":["local","d0.n0.y"],"n5":["local","d0.n0.x"],"n6":["tuple",[]],"n7":["literal","v0"]}` |
| P05 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["local","d0.n0.y"]}` |
| P06 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["local","d0.n0.x"]}` |
| P07 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v1"],"n3":["local","d0.n0.x"]}` |
| P08 | d0 | d0 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d0.p0"],"n2":["literal","v5"],"n3":["call","d1",["n4"]],"n4":["local","d0.n0.x"]}` |
| P08 | d0 | d1 | p0 | n0 | `{"n0":["for","n1","n2","n3"],"n1":["local","d1.p0"],"n2":["literal","v5"],"n3":["local","d1.n0.y"]}` |

## L16 · Loop bound and seed

Use the supplied order. For every row in this table, the selection is d0.n2, visit 1. Run the ordinary observer and then linked-exact on separate identical starts.

| ID | Program | Offered handles in order | A0 map | Supplied grant | Interruption |
|---|---|---|---|---|---|
| G01 | P01 | h0 | A01 | `{"W":10,"C":4}` | none |
| G02 | P02 | h0 | A01 | `{"W":10,"C":4}` | none |
| G03 | P03 | h0 | A01 | `{"W":10,"C":4}` | none |
| G04 | P04 | h0 | A01 | `{"W":10,"C":4}` | none |
| G05 | P01 | h0 | A01 | `{"W":3,"C":0}` | none |
| G06 | P01 | h0 | A01 | `{"W":2,"C":0}` | none |
| G07 | P02 | h0 | A01 | `{"W":3,"C":1}` | none |
| G08 | P02 | h0 | A01 | `{"W":2,"C":1}` | none |
| G09 | P02 | h0 | A01 | `{"W":3,"C":0}` | none |
| G10 | P03 | h0 | A01 | `{"W":3,"C":0}` | none |
| G11 | P03 | h0 | A01 | `{"W":1,"C":0}` | none |
| G12 | P03 | h0 | A06 | `{"W":10,"C":4}` | none |
| G13 | P03 | h0 | A01 | `{"C":4}` | none |
| G14 | P03 | h0 | A01 | `{"W":0,"C":4}` | none |
| G15 | P04 | h0 | A01 | `{"W":7,"C":1}` | none |

## L17 · Loop turn

For every row in this table, the selection is d0.n0.turn, visit 3. Use the same observer order and fresh starts.

| ID | Program | Offered handles in order | A0 map | Supplied grant | Interruption |
|---|---|---|---|---|---|
| G16 | P05 | h0 | A04 | `{"W":1000,"C":3}` | none |
| G17 | P05 | h0 | A04 | `{"W":1000,"C":4}` | none |
| G18 | P05 | h0 | A05 | `{"W":1000,"C":8}` | none |
| G19 | P05 | h0 | A05 | `{"W":1000,"C":9}` | none |
| G20 | P05 | h0 | A02 | `{"W":3,"C":5}` | none |
| G21 | P05 | h0 | A02 | `{"W":1000,"C":0}` | none |
| G22 | P05 | h0 | A02 | `{"W":3,"C":0}` | none |
| G23 | P05 | h0 | A03 | `{"W":1000,"C":1}` | none |
| G24 | P06 | h0 | A03 | `{"W":1000,"C":1}` | none |
| G25 | P07 | h0 | A03 | `{"W":1000,"C":1}` | none |
| G26 | P06 | h0 | A04 | `{"W":1000,"C":4}` | none |
| G27 | P03 | h0 | A04 | `{"W":1000,"C":15}` | none |
| G28 | P03 | h0 | A04 | `{"W":1000,"C":14}` | none |
| G29 | P08 | h0 | A04 | `{"W":1000,"C":7}` | none |
| G30 | P08 | h0 | A04 | `{"W":1000,"C":6}` | none |
| G31 | P08 | h0 | A04 | `{"W":1000,"C":4}` | none |
| G32 | P05 | h0 | A04 | `{"W":1000,"C":10}` | host stop (memory guard) at d0.n0.turn, visit 3, after its hold |
| G33 | P05 | h0 | A04 | `{"W":1000,"C":10}` | host stop (memory guard) at d0.n0.turn, visit 3, after its commit |

<a id="operations"></a>

## Scoped operation rules

### L05 · Entry and reads

The starting pool contains the admitted inputs, literals and built-ins. Configuration and admission precede the event sequence. Resolve the supplied export limits and program and look up the ordered offered handles in the complete map named by the start. A missing required limit gives a pre-entry configuration report. An offered handle absent from its complete map gives a pre-entry admission report. Record the subject, locus and cause. The rules give no priority between simultaneous pre-entry faults. Zero is a valid grant on either axis.

The entry, read, tuple and arithmetic prices used here are candidate trial rows. The ordinary-call work rate and run-wide prepayment check come from a scoped decision. Applying them here to unary calls with zero construction is proposed. At the top entry, quote (1,0) for binding the admitted input reference to the entry parameter. A literal occurrence quotes (1,0) for selecting its pooled reference. A local occurrence quotes (1,0) for selecting its resolved binder’s reference in the current activation. Each event applies WorkCheck. On payment, hold the pair, stage the indicated binding or selection and commit. Only a paid entry runs the entry body. Repeated written occurrences are evaluated separately.

### L06 · Ordinary call

Evaluate the arguments once each from left to right. A stopped argument propagates before a call quote. For an obtained argument vector at a reached call, quote (1,0) and apply WorkCheck. At every reached quote, including a refused one, each ordered argument position of the written call requires a distinct earlier paid event from the successful evaluation of that argument. The assignment is injective across all reached written calls, visits and activations in the run. A literal or local argument uses its own Commit. A returned call used as an argument can use its caller-site call Commit once it returns. A missing or repeated assignment leaves this evidence unverified. Record the assignment at Quote.

On payment hold the pair, stage the ordered parameter bindings and commit them together with the debit and record. Enter the callee in a fresh activation under the remaining pair. Body transfer has no second entry charge. A returned result forwards the particular reference obtained by the callee. Distinguish the call Commit that installed its parameters from the event that obtained the returned reference. A callee stop preserves its original witness.

### L07 · Tuple formation

Evaluate each written field once in order, including repeated positions. Propagate a stopped field. For the j obtained fields accumulate s, counting each position. A natural contributes its validated binary width. A tuple or built-in none contributes one. Read j and the accumulated sum at the quote. Request (s+j+1, j+1) and apply PairCheck. On payment hold the pair, stage a header with j slots referring to the field nodes in order, and commit. Formation pays the full logical construction on every occurrence, even if the contents are already interned.

### L08 · Arithmetic on an admitted wrong kind

Evaluate the two ordered operands once. For binary addition, truncated subtraction or multiplication on the admitted forms, a non-natural operand selects this rule. Inspect validated kind headers. Define h(z) as the binary width for a natural and one for a tuple or built-in none. The request is (h(left)+h(right)+1, 0). Apply WorkCheck. After a successful hold select the existing built-in none and commit. The selection constructs nothing. Bind the specific operation and both operand identities. An unsupported descriptor or input combination is a pre-entry matter.

### L09 · Natural addition

For obtained naturals x and y, let a = bits(x), d = bits(y), m = max(a,d), p = bits(2(a+d+2)), R = m+1 and T = 4p. Use the validated widths to quote work w = a+d+R+T+2(m+1). Exact construction is bits(x+y).

- On insufficient work, report the work deficit. Use only the headers to form the possible widths S = {a+1} if a=d and a≥2, or {m,m+1} otherwise. With available construction C keep the deficit image {max(0,s−C) for s in S}, its minimum and the symbolic max(0,bits(x+y)−C) bound to both ordered operand identities. Report sufficient if the maximum of the image is zero, short if its minimum is positive, and undetermined otherwise. A singleton certifies the deficit. No exact size pass, hold or debit occurs.
- On sufficient work, hold work and perform the read-only size pass, including at zero construction balance. If the measured construction exceeds C, report the measured size and deficit, release the work hold and preserve both pre-attempt balances.
- If affordable, reserve the full pair, stage the natural, then commit the result, debit and mandatory record together. Only a successful commit publishes the value. Apply an interruption at its reached stage.

<a id="record-contract"></a>

## Records and observations

### L10 · Settlement and fragments

An *event* is a reached transition at a particular site and visit. A *fragment* records one logical stage of that event. A *grant* is a pair (W,C) of remaining work and construction credits. A *hold* privately reserves credit. A *commit* publishes the result or bindings, paired debit and mandatory record together.

The separate allowances, zero debit on refusal, work priority when both are short and atomic Commit are decided. This trial’s fragment grammar and scheduled physical-stop rules are proposed. Quote after obtaining all prerequisite values. WorkCheck tests work affordability. PairCheck is one fragment that tests work first and then tests the construction demand known at quote time. It takes no hold until both tests pass. At a refusal record both deficits where known, with each deficit equal to the excess of request over available credit, floored at zero. Work is primary if both are short. Preserve earlier commits. A refusal before a hold ends at its check. A failure after a provisional hold releases that hold. Each refusal debits (0,0). At a settled boundary the grant at the start of the run equals the cumulative committed debit plus the remaining pair. While a hold is live its credit is unavailable.

| Reached event | On work refusal | On construction refusal | On payment |
|---|---|---|---|
| Top entry | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage entry binding → Commit |
| Literal read | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage pooled reference → Commit |
| Local read | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage resolved binding’s reference → Commit |
| Ordinary call | Quote → WorkCheck | — | Quote → WorkCheck → hold → stage ordered parameter bindings → Commit |
| Natural addition | Quote → WorkCheck, with the width check | Quote → WorkCheck → work hold → size pass → ConstructionCheck → release | Quote → WorkCheck → work hold → size pass → full hold → stage natural → Commit |
| Arithmetic on a wrong kind | Quote → WorkCheck | — | Quote → WorkCheck → hold → select the admitted none → Commit |
| Tuple formation | Quote → PairCheck | Quote → PairCheck | Quote → PairCheck → hold → stage header and slots in position order → Commit |
| Loop turn | Quote → PairCheck | Quote → PairCheck | Quote → PairCheck → hold → stage the index natural and the counter and accumulator bindings → Commit |

In an argument or field list concatenate the child fragments in written order. A call contributes its own fragments after its argument and before its callee body. A primitive or tuple follows its operands or fields. An iteration contributes bound, then seed, then each reached turn and that turn’s reached body. Forwarding, entering the called body after call commit, and propagating a stop add no separate fragment.

### L11 · Evidence and interruption

For each attempted event bind the build and descriptors, admitted identities, program, definition, activation, site and visit, prior prefix, ordered operand or binding sources, available balances and grant supplier. Retain the reached fragments, request or available width evidence, provisional and full holds, terminal phase, stage or publication, debit, settled balances and committed prefix as applicable. Keep the loop’s bound, seed and their origins, the turn indices and widths, binder origins, and returned body references. A refusal binds its limiting scope, requested components, deficits and original site and visit. Identity sharing preserves the charge for each logical construction.

Apply the supplied intervention only if its site, visit and stage are reached. On a turn stopped after its hold, record the physical cause, site, visit, stage, outstanding reservation, committed pair and prior prefix. Stop before staging, release the hold as the final fragment and publish no binding or debit. On a turn stopped after Commit, retain the debit, bindings and visible prefix. There is no outstanding reservation. Both interventions precede entry to that turn’s body. Distinguish the scheduled physical cause from an allowance stop.

### L12 · Observation

An *observer* selects fields from the run’s record. Ordinary projects the returned value in the result slot or the visible stop in the stop slot with its allowance axis or scheduled physical cause. It also projects the public actions and later-readable state, both empty at this export.

Linked-exact projects ordinary plus the selected event’s paired debit and an available pair. If the selected event committed, take the balance immediately after that Commit, including when a later event stops the run. When the run stops and the selection never committed, use (0,0) as its debit and sample after stop cleanup. On an admitted return with the selection unreached, use (0,0) and the final settled pair. The owner chose this end sample for the trial. This is the trial end-sample rule under Observers in `MEMO-CONTRACT.md`. A pre-entry report has no event sequence or projection under either observer. Keep private witnesses separate from purchased fields.

The trial operational relation is proposed and supplies starts, steps and ends. The required direction is actual-to-reference inclusion. Evidence from actual execution remains open. When checking a contract, compare the actual purchased record with the reference records at the same start, grant and observer. A paper derivation gives the reference record for the supplied rules.
