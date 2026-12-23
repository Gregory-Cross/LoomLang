# Ten documents worked out by hand

INFERENCE throughout: read from the page (EDITION.md), its contract, PROGRAM-INPUT.md and the operation pages, before the set or any evaluator was opened. Names of formed values follow the owner's decision: the k-th value formed is "formed k".

## Choice of the ten

Rule, written before working. Take SHA-256 of "second-review|" and the name, for all 125 names, and go up that order. Leave out refusals, that is documents that end before entry. There are eight kinds: stop before quote, stop under the hold, stop after Commit, cut of work, cut of construction, failure, return with calls, other return. No kind is taken more than twice. A document is also skipped when the places left would then be fewer than the required kinds still missing (all but "other return" are required).

Kept, with the place in the order: 1, 2, 4, 7, 9, 12, 14, 26, 31, 48. Places 3, 5, 6, 8, 10, 11, 13, 15, 17, 20, 22, 23, 27, 28 and 32 to 47 except those named below are refusals by their form. Place 8 (offered-and-literal-walks-share-one-bound) is one because its two roots make 65,535 visits each, 131,070 together, above 100,000. Skipped because their kind had two already or because the last places were kept for missing kinds: 16, 18, 19, 21, 24, 25, 29, 30, 36, 39, 42, 46, 47.

## Signs

Pairs are (work,construction). An origin is the number of the Commit that supplied the operand. "commit k" in the last column is the Commit that bound a parameter, "prefix k" the number of Commits when a let bound it. "callee k" is the activation that the call opens. In a projection H is a construction header, S*k* the k-th slot, N a natural payload, @*k* the failure argument. In a frame, done lists reference/origin/contribution. The outcome "paid-stop" is a Commit with the stop beside it. Linked: selected_debit and available are for linked-exact alone; ordinary has the same line without them. All debits of paid events equal their request.

## 1. stop-before-quote-at-entry

Entry is the first priced site and the plan names its visit 1 with "before-quote". So nothing is quoted, held or debited. No Commit has made activation 1, so `activation` is null. No frame is open. The selected event never commits: sample (0,0) and the final balance.

Context: admitted_input n, entry_reference n, canonical_zero canonical. Lines in all, projection included: 2.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (999,99) |  |  | stop-before-quote | (999,99) | 0 |  |  |  |  |  |

Stop: {"after": "before-quote", "cause": "power-loss", "site": "d.entry", "visit": 1, "committed_prefix": 0, "committed_pair": [0, 0], "outstanding": [0, 0], "frames": null}

Projection: {"kind": "stop-cause", "content": "power-loss", "accesses": null, "selected_debit": [0, 0], "available": [999, 99]}

## 2. one-formed-value-twice-in-a-tuple-a-case-and-a-call

Add of 1 and 1: a=b=1, m=1, 2(a+b+2)=8 has four binary digits, so p=4. Work 1+1+(1+1)+16+2·2 = 24. The sum 2 has two digits, so construction 2. It is the first value formed. The let line comes after the add's Commit 4, before the first read of the let binder, so its reads carry prefix 4. Tuple f.z: s=2+2+2=6, work 6+3+1=10, construction 4. Case: the payload is a tuple, contribution 1, so (3,2). Outer tuple: fields 2, 2 and a case, s=2+2+1=5, work 9, construction 4. The third field returns from the call; its actual origin is the producing case, Commit 14 (the caller-site Commit 9 would count only for a call argument). Sum of debits: work 57, construction 12; 99−57=42, 99−12=87.

Context: admitted_input n, entry_reference n. Lines in all, projection included: 17.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (99,99) | (1,0) |  | paid | (98,99) | 0 | 1 | n | 1 |  |  |
| 2 | d.s1 | 1 | 1 | local.read |  | (98,99) | (1,0) |  | paid | (97,99) | 1 | 2 | n | 1 |  | commit 1 |
| 3 | d.s2 | 1 | 1 | local.read |  | (97,99) | (1,0) |  | paid | (96,99) | 2 | 3 | n | 1 |  | commit 1 |
| 4 | d.s | 1 | 1 | add.natural | a=1 b=1 m=1 p=4 c=2 | (96,99) | (24,2) |  | paid | (72,97) | 3 | 4 | formed 1 | 2 | (2,3) |  |
| 5 | d.x |  |  | *let-extension* |  |  |  |  |  |  |  |  |  |  |  |  |
| 6 | d.t1 | 1 | 1 | local.read |  | (72,97) | (1,0) |  | paid | (71,97) | 4 | 5 | formed 1 | 2 |  | prefix 4 |
| 7 | d.t2 | 1 | 1 | local.read |  | (71,97) | (1,0) |  | paid | (70,97) | 5 | 6 | formed 1 | 2 |  | prefix 4 |
| 8 | d.c1 | 1 | 1 | local.read |  | (70,97) | (1,0) |  | paid | (69,97) | 6 | 7 | formed 1 | 2 |  | prefix 4 |
| 9 | d.c2 | 1 | 1 | local.read |  | (69,97) | (1,0) |  | paid | (68,97) | 7 | 8 | formed 1 | 2 |  | prefix 4 |
| 10 | d.c | 1 | 1 | call.ordinary | k=2 | (68,97) | (1,0) |  | paid | (67,97) | 8 | 9 | callee 2 |  | (7,8) |  |
| 11 | f.z1 | 1 | 2 | local.read |  | (67,97) | (1,0) |  | paid | (66,97) | 9 | 10 | formed 1 | 2 |  | commit 9 |
| 12 | f.z2 | 1 | 2 | local.read |  | (66,97) | (1,0) |  | paid | (65,97) | 10 | 11 | formed 1 | 2 |  | commit 9 |
| 13 | f.z3 | 1 | 2 | local.read |  | (65,97) | (1,0) |  | paid | (64,97) | 11 | 12 | formed 1 | 2 |  | commit 9 |
| 14 | f.z | 1 | 2 | tuple.form | h=2,2,2 j=3 | (64,97) | (10,4) |  | paid | (54,93) | 12 | 13 | formed 2 | ⟨2,2,2⟩ | (10,11,12) |  |
| 15 | f.y | 1 | 2 | case.form | h=1 | (54,93) | (3,2) |  | paid | (51,91) | 13 | 14 | formed 3 | a.0(⟨2,2,2⟩) | (13) |  |
| 16 | d.t | 1 | 1 | tuple.form | h=2,2,1 j=3 | (51,91) | (9,4) |  | paid | (42,87) | 14 | 15 | formed 4 | ⟨2,2,a.0(⟨2,2,2⟩)⟩ | (5,6,14) |  |

Line 5: {"line": "let-extension", "site": "d.x", "binder": "d.x", "bound_at_prefix": 4, "value": "formed 1", "initializer_commit": 4, "activation": 1, "after": [72, 97], "commits_before": 4}

Projection: {"kind": "result", "content": "⟨2,2,a.0(⟨2,2,2⟩)⟩", "accesses": "H S1 N S2 N S3 H S1 H S1 N S2 N S3 N", "selected_debit": [9, 4], "available": [42, 87]}

## 3. stop-before-a-quote-inside-two-operations

The add x asks first for y, the sub y asks first for a. The stop comes before the read of a. Two frames wait, outer add then inner sub, each at its first position and with nothing obtained. The selected entry has paid (1,0) and left (999,1000).

Context: admitted_input i, entry_reference i. Lines in all, projection included: 3.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (1000,1000) | (1,0) |  | paid | (999,1000) | 0 | 1 | i | 1 |  |  |
| 2 | d.a | 1 | 1 | local.read |  | (999,1000) |  |  | stop-before-quote | (999,1000) | 1 |  |  |  |  | commit 1 |

Stop: {"after": "before-quote", "cause": "c", "site": "d.a", "visit": 1, "committed_prefix": 1, "committed_pair": [1, 0], "outstanding": [0, 0], "frames": "primitive d.x child d.y position 1 done none; primitive d.y child d.a position 1 done none"}

Projection: {"kind": "stop-cause", "content": "c", "accesses": null, "selected_debit": [1, 0], "available": [999, 1000]}

## 4. the-entry-is-written-second

The member `entry` names d. The order in which definitions are written plays no part. A plain call writes no rule line.

Context: admitted_input n, entry_reference n. Lines in all, projection included: 5.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (999,99) | (1,0) |  | paid | (998,99) | 0 | 1 | n | 1 |  |  |
| 2 | d.y | 1 | 1 | local.read |  | (998,99) | (1,0) |  | paid | (997,99) | 1 | 2 | n | 1 |  | commit 1 |
| 3 | d.x | 1 | 1 | call.ordinary | k=1 | (997,99) | (1,0) |  | paid | (996,99) | 2 | 3 | callee 2 |  | (2) |  |
| 4 | f.x | 1 | 2 | local.read |  | (996,99) | (1,0) |  | paid | (995,99) | 3 | 4 | n | 1 |  | commit 3 |

Projection: {"kind": "result", "content": "1", "accesses": "N", "selected_debit": [1, 0], "available": [998, 99]}

## 5. stop-commit-at-literal

Case option.1 over 2: contribution 2, price (4,2), first value formed. Its payload came through the call; the actual origin is the callee's read, Commit 4. The literal pays and then the run stops. Six Commits, debits 1+1+1+1+4+1=9 work and 2 construction. The outer tuple waits at field 2 with field 1 read (contribution 1, origin Commit 5), and length waits for its operand.

Context: admitted_input n, entry_reference n, canonical_zero canonical. Lines in all, projection included: 7.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (999,99) | (1,0) |  | paid | (998,99) | 0 | 1 | n | 2 |  |  |
| 2 | d.b | 1 | 1 | local.read |  | (998,99) | (1,0) |  | paid | (997,99) | 1 | 2 | n | 2 |  | commit 1 |
| 3 | d.a | 1 | 1 | call.ordinary | k=1 | (997,99) | (1,0) |  | paid | (996,99) | 2 | 3 | callee 2 |  | (2) |  |
| 4 | f.x | 1 | 2 | local.read |  | (996,99) | (1,0) |  | paid | (995,99) | 3 | 4 | n | 2 |  | commit 3 |
| 5 | d.c | 1 | 1 | case.form | h=2 | (995,99) | (4,2) |  | paid | (991,97) | 4 | 5 | formed 1 | option.1(2) | (4) |  |
| 6 | d.i | 1 | 1 | literal.read |  | (991,97) | (1,0) |  | paid-stop | (990,97) | 5 | 6 | t | ⟨2⟩ |  |  |

Stop: {"after": "commit", "cause": "power-loss", "site": "d.i", "visit": 1, "committed_prefix": 6, "committed_pair": [9, 2], "outstanding": [0, 0], "frames": "formation d.x child d.l position 2 done formed 1/5/1; primitive d.l child d.i position 1 done none"}

Projection: {"kind": "stop-cause", "content": "power-loss", "accesses": null, "selected_debit": [1, 0], "available": [990, 97]}

## 6. stop-hold-at-sub

The first six events are those of the last document. Length of a one-field tuple: 1+bits(1)=2 work, bits(1)=1 construction; the number 1 is no pool entry, second value formed. Get at 0: 2+bits(0)=3, returns field zero, an existing reference, so no new name. The site m1 is evaluated twice, visits 1 and 2. Sub of 2 and 2: a=b=2, m=2, 2(a+b+2)=12 has four digits, p=4. Work 2+2+2+16+2·3=28; result 0, one digit. Outstanding (28,1) at the stop, then one release, so the balance is again (981,96). Twelve Commits, work 6 reads-and-calls and the case =9, then 2+1+1+3+1+1=9, together 18; construction 2+1=3. No third name is published.

Context: admitted_input n, entry_reference n, canonical_zero canonical. Lines in all, projection included: 14.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (999,99) | (1,0) |  | paid | (998,99) | 0 | 1 | n | 2 |  |  |
| 2 | d.b | 1 | 1 | local.read |  | (998,99) | (1,0) |  | paid | (997,99) | 1 | 2 | n | 2 |  | commit 1 |
| 3 | d.a | 1 | 1 | call.ordinary | k=1 | (997,99) | (1,0) |  | paid | (996,99) | 2 | 3 | callee 2 |  | (2) |  |
| 4 | f.x | 1 | 2 | local.read |  | (996,99) | (1,0) |  | paid | (995,99) | 3 | 4 | n | 2 |  | commit 3 |
| 5 | d.c | 1 | 1 | case.form | h=2 | (995,99) | (4,2) |  | paid | (991,97) | 4 | 5 | formed 1 | option.1(2) | (4) |  |
| 6 | d.i | 1 | 1 | literal.read |  | (991,97) | (1,0) |  | paid | (990,97) | 5 | 6 | t | ⟨2⟩ |  |  |
| 7 | d.l | 1 | 1 | length.tuple | j=1 | (990,97) | (2,1) |  | paid | (988,96) | 6 | 7 | formed 2 | 1 | (6) |  |
| 8 | d.g1 | 1 | 1 | literal.read |  | (988,96) | (1,0) |  | paid | (987,96) | 7 | 8 | t | ⟨2⟩ |  |  |
| 9 | d.g2 | 1 | 1 | literal.read |  | (987,96) | (1,0) |  | paid | (986,96) | 8 | 9 | canonical zero | 0 |  |  |
| 10 | d.g | 1 | 1 | get.inside | bits(i)=1 | (986,96) | (3,0) |  | paid | (983,96) | 9 | 10 | n | 2 | (8,9) |  |
| 11 | d.m1 | 1 | 1 | literal.read |  | (983,96) | (1,0) |  | paid | (982,96) | 10 | 11 | n | 2 |  |  |
| 12 | d.m1 | 2 | 1 | literal.read |  | (982,96) | (1,0) |  | paid | (981,96) | 11 | 12 | n | 2 |  |  |
| 13 | d.s | 1 | 1 | sub.natural | a=2 b=2 m=2 p=4 c=1 | (981,96) | (28,1) |  | stop-hold | (981,96) | 12 |  |  |  | (11,12) |  |

Stop: {"after": "hold", "cause": "power-loss", "site": "d.s", "visit": 1, "committed_prefix": 12, "committed_pair": [18, 3], "outstanding": [28, 1], "frames": "formation d.x child d.s position 4 done formed 1/5/1, formed 2/7/1, n/10/2"}

Projection: {"kind": "stop-cause", "content": "power-loss", "accesses": null, "selected_debit": [0, 0], "available": [981, 96]}

## 7. a-ruled-call-stopped-after-its-commit-writes-no-rule-line

The call commits, and the stop comes before the transfer. A ruled call stopped at any of the three boundaries writes no rule line, so three events and the projection are all. Its argument frame closed when it became ready.

Context: admitted_input v0, entry_reference v0, coverage f=all-variable-head. Lines in all, projection included: 4.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | main.entry | 1 | null | top.entry |  | (100,30) | (1,0) |  | paid | (99,30) | 0 | 1 | v0 | 7 |  |  |
| 2 | main.x1 | 1 | 1 | literal.read |  | (99,30) | (1,0) |  | paid | (98,30) | 1 | 2 | v0 | 7 |  |  |
| 3 | main.c | 1 | 1 | call.ordinary | k=1 | (98,30) | (1,0) |  | paid-stop | (97,30) | 2 | 3 | callee 2 |  | (2) |  |

Stop: {"after": "commit", "cause": "review-stop", "site": "main.c", "visit": 1, "committed_prefix": 3, "committed_pair": [3, 0], "outstanding": [0, 0], "frames": null}

Projection: {"kind": "stop-cause", "content": "review-stop", "accesses": null, "selected_debit": [1, 0], "available": [97, 30]}

## 8. cut-of-construction-in-a-tuple

Tuple of one field of width 1: work 1+1+1=3, construction 1+1=2. Work 7 suffices; construction 1 is one short. The pair test holds nothing before both parts pass.

Context: admitted_input n, entry_reference n. Lines in all, projection included: 4.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (9,1) | (1,0) |  | paid | (8,1) | 0 | 1 | n | 1 |  |  |
| 2 | d.y | 1 | 1 | local.read |  | (8,1) | (1,0) |  | paid | (7,1) | 1 | 2 | n | 1 |  | commit 1 |
| 3 | d.x | 1 | 1 | tuple.form | h=1 j=1 | (7,1) | (3,2) | (0,1) | refused-construction | (7,1) | 2 |  |  |  | (2) |  |

Projection: {"kind": "stop-axis", "content": "construction", "accesses": null, "selected_debit": [1, 0], "available": [8, 1]}

## 9. cut-of-work-in-a-wrong-kind

A tuple and a number of width 1: work 1+1+1=3, construction 0. Balance 2, one short. This event has both numbers in its request, since it is no arithmetic on two naturals.

Context: admitted_input n, entry_reference n. Lines in all, projection included: 5.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (5,99) | (1,0) |  | paid | (4,99) | 0 | 1 | n | 1 |  |  |
| 2 | d.y | 1 | 1 | literal.read |  | (4,99) | (1,0) |  | paid | (3,99) | 1 | 2 | t | ⟨1⟩ |  |  |
| 3 | d.z | 1 | 1 | local.read |  | (3,99) | (1,0) |  | paid | (2,99) | 2 | 3 | n | 1 |  | commit 1 |
| 4 | d.x | 1 | 1 | add.wrong-kind | h=1,1 | (2,99) | (3,0) | (1,0) | refused-work | (2,99) | 3 |  |  |  | (2,3) |  |

Projection: {"kind": "stop-axis", "content": "work", "accesses": null, "selected_debit": [1, 0], "available": [4, 99]}

## 10. a-failure-after-two-rejected-heads-names-three-arguments

Head 0 takes u for argument 1 without a read, then asks a.0 of a.1(1): the tag differs at position 2, depth 0, after one read of a header. Head 1 takes u and w, then asks a.0 of the number 2: no case, position 3, depth 0, one header read. No head is left. The call stays paid, the failure names all three arguments in order, nothing is held. No head has only variables, so the manifest gives the unmatched call as possible.

Context: admitted_input n, entry_reference n, coverage f=coverage-unestablished, possible unmatched-call. Lines in all, projection included: 7.

| # | site | visit | activation | row | sizes | before | request | deficits | outcome | after | commits before | commit | value | text | origins | binding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d.entry | 1 | null | top.entry |  | (99,99) | (1,0) |  | paid | (98,99) | 0 | 1 | n | 1 |  |  |
| 2 | d.x1 | 1 | 1 | local.read |  | (98,99) | (1,0) |  | paid | (97,99) | 1 | 2 | n | 1 |  | commit 1 |
| 3 | d.x2 | 1 | 1 | literal.read |  | (97,99) | (1,0) |  | paid | (96,99) | 2 | 3 | c | a.1(1) |  |  |
| 4 | d.x3 | 1 | 1 | literal.read |  | (96,99) | (1,0) |  | paid | (95,99) | 3 | 4 | m | 2 |  |  |
| 5 | d.x | 1 | 1 | call.ordinary | k=3 | (95,99) | (1,0) |  | paid | (94,99) | 4 | 5 | callee 2 |  | (2,3,4) |  |
| 6 | d.x |  |  | *rule-selection* |  |  |  |  |  |  |  |  |  |  |  |  |

Line 6: {"line": "rule-selection", "site": "d.x", "visit": 1, "activation": 1, "callee_activation": 2, "call_commit": 5, "target": "f", "selection": "unmatched", "phase": "RuleSelection", "arguments": ["n", "c", "m"], "origins": [2, 3, 4], "rejected": [{"rule": 0, "failing_position": 2, "payload_depth": 0, "reason": "different-tag", "expected": "a.0", "observed": "a.1", "accesses": 1, "discarded": ["u"]}, {"rule": 1, "failing_position": 3, "payload_depth": 0, "reason": "non-case", "expected": null, "observed": null, "accesses": 1, "discarded": ["u", "w"]}], "after": [94, 99], "held": 0}

Projection: {"kind": "failure", "content": "f: 1, a.1(1), 2", "accesses": "N@1 H@2 S1@2 N@2 N@3", "selected_debit": [1, 0], "available": [94, 99]}
