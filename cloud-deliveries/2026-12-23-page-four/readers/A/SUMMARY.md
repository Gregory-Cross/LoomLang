# Summary of the twelve runs (worked out from the text, nothing was run)

How to read: `site#visit before [W,C] requested deficits phase → after`. Every line is a `private-event` unless marked *structure* or *projection*. Reads and the entry cost [1,0], deficits [0,0], phase Commit. "F k" is `["formed",k]`; "zero" is `["canonical","natural-zero"]`.

## 01 — ordinary — exit 0 — 5 lines
1. d.entry#1 [300,5] [1,0] [0,0] Commit → [299,5]
2. d.a#1 [299,5] [1,0] [0,0] Commit
3. d.b#1 [298,5] [1,0] [0,0] Commit (value: zero, literal text "z")
4. d.m#1 mul [297,5] [54,1] [0,0] Commit → [243,4]. a=3 b=1 R=4 p=4 T=32 γ=14
5. projection `result` 0

Formed: F1 = 0 (not the standing zero).

## 02 — linked-exact — exit 0 — 7 lines
1. d.entry#1 [400,30] [1,0] [0,0] Commit
2. d.a#1 [399,30] [1,0] [0,0] Commit
3. d.b#1 [398,30] [1,0] [0,0] Commit
4. d.q#1 divmod.funded [397,30] [128,7] [0,0] Commit → [269,23]. a=4 b=3 B=4 K=2 L=3 R=8 p=5 T=44 γ=69
5. d.i#1 [269,23] [1,0] [0,0] Commit
6. d.g#1 get.inside [268,23] [3,0] [0,0] Commit → [265,23]
7. projection `result` 3, `selected_debit` [128,7], `available` [269,23]

Formed: F1 = 2 (quotient), F2 = 3 (remainder), F3 = ⟨2,3⟩. The get hands on F2.

## 03 — ordinary — exit 0 — 6 lines
1. d.entry#1 [100,0] [1,0] [0,0] Commit
2. d.f#1 [99,0] [1,0] [0,0] Commit
3. d.a#1 [98,0] [1,0] [0,0] Commit
4. d.b#1 [97,0] [1,0] [0,0] Commit
5. d.s#1 shr far [96,0] [26,1] [0,1] ConstructionCheck → [96,0]. a=3 b=5 > bits(3)=2, R=1 p=4 T=16 γ=1. Phases Quote, WorkCheck, WorkHold, ConstructionCheck, Release
6. projection `stop` {axis: construction}

Formed: none. A refusal for construction writes no S, D or classification (S would be interval 1..1).

## 04 — linked-exact — exit 0 — 7 lines
1. d.entry#1 [33,2] [1,0] [0,0] Commit
2. *structure* analysis-enter d.c#1, available [32,2], prefix 1
3. d.a#1 [32,2] [1,0] [0,0] Commit
4. d.a#2 [31,2] [1,0] [0,0] Commit
5. d.s#1 xor [30,2] [37,null] [7,null] WorkCheck → [30,2]. a=b=4 R=4 p=5 T=20 γ=5
6. *structure* analysis-subject-cut d.c#1, available [30,2], prefix 3
7. projection `stop` {axis: work}, `selected_debit` [1,0], `available` [30,2]

Formed: none. S = interval 1..3, D = interval 0..1, minimum 0, exact both null, **undetermined**.

## 05 — ordinary — exit 0 — 5 lines
1. d.entry#1 [12,1] [1,0] [0,0] Commit
2. d.a#1 [11,1] [1,0] [0,0] Commit
3. d.b#1 [10,1] [1,0] [0,0] Commit
4. d.m#1 shl [9,1] [null,null] [null,null] WorkCheck → [9,1]. a=1 b=6, bits(9)+2 = 6 ≤ 6: **certified stop**
5. projection `stop` {axis: work}

Formed: none. l=32, u=63.
S = `{"kind":"point-interval","lower":{"minus":0,"plus":1,"power":5},"point":1,"upper":{"minus":1,"plus":1,"power":6}}`
D = `{"kind":"point-interval","lower":{"minus":1,"plus":1,"power":5},"point":0,"upper":{"minus":2,"plus":1,"power":6}}`
minimum 0, exact both null, **undetermined**. Certificate: available 9, power 5, width 6.

## 06 — linked-exact — exit 0 — 5 lines
1. d.entry#1 [200,9] [1,0] [0,0] Commit
2. d.a#1 [199,9] [1,0] [0,0] Commit
3. d.b#1 [198,9] [1,0] [0,0] Commit
4. d.q#1 divmod.short [197,9] [64,6] [0,0] Commit → [133,3], `terminal` has `commit` and `stop` (after commit, cause power, committed_pair [67,6], committed_prefix 4, scheduled_stage after_commit). a=2 b=4 K=1 L=2 R=6 p=5 T=40 γ=12. Range: operand 1, 1..0, remainder-emission
5. projection `stop` {cause: power}, `selected_debit` [64,6], `available` [133,3]

Formed: F1 = 0, F2 = 3, F3 = ⟨0,3⟩. d.a2 and d.t are not reached.

## 07 — ordinary — exit 0 — 14 lines
1. d.entry#1 [300,60] [1,0] [0,0] Commit
2. d.u#1 [299,60] [1,0] [0,0] Commit
3. d.u#2 [298,60] [1,0] [0,0] Commit
4. d.s#1 sub [297,60] [37,1] [0,0] Commit → [260,59]
5. *structure* let-extension d.l, available [260,59], bound_at_prefix 4, reference F1
6. d.a#1 [260,59] [1,0] [0,0] Commit
7. d.v#1 [259,59] [1,0] [0,0] Commit (F1)
8. d.q#1 divmod.zero [258,59] [8,3] [0,0] Commit → [250,56]. a=3 b=1, p=4 shown, R=3 T=0 γ=1; divisor known by the zero mark
9. d.k#1 [250,56] [1,0] [0,0] Commit
10. d.k2#1 [249,56] [1,0] [0,0] Commit (F1)
11. d.w#1 tuple [248,56] [6,3] [0,0] Commit → [242,53]
12. d.r#1 length.tuple [242,53] [3,2] [0,0] Commit → [239,51]
13. d.g#1 tuple [239,51] [6,3] [0,0] Commit → [233,48]
14. projection `result` "⟨⟨0,7⟩,2⟩". Accesses in order: header F5; slot 1; header F2; slot 1; payload zero; slot 2; payload x; slot 2; payload F4 (9 items)

Formed: F1 = 0, F2 = ⟨zero,x⟩ = ⟨0,7⟩, F3 = ⟨2,0⟩, F4 = 2, F5 = ⟨F2,F4⟩. `canonical_zero` is absent, though the name occurs as a slot.

## 08 — ordinary — exit 0 — 8 lines
1. d.entry#1 [100,10] [1,0] [0,0] Commit
2. d.a1#1 [99,10] [1,0] [0,0] Commit
3. d.t#1 tuple [98,10] [4,2] [0,0] Commit → [94,8]
4. d.a#1 [94,8] [1,0] [0,0] Commit
5. d.o#1 or.wrong-kind [93,8] [4,0] [0,0] Commit → [89,8], hands on `["builtin","none"]`
6. d.c#1 call [89,8] [1,0] [0,0] Commit → [88,8]
7. *structure* rule-selection d.c#1: unmatched, call_commit_ordinal 6, callee_activation 2, available [88,8]; rule 0 rejected, different-tag, expected ["option",2,1], observed ["option",2,0]
8. projection `failure` {held: [], payload: {arguments: ["option.0(⟨⟩)"], definition: "f"}}

Formed: F1 = ⟨3⟩ alone.

## 09 — ordinary — exit 0 — 5 lines
1. d.entry#1 [150,4] [1,0] [0,0] Commit
2. d.a#1 [149,4] [1,0] [0,0] Commit
3. d.b#1 [148,4] [1,0] [0,0] Commit
4. d.q#1 divmod.funded [147,4] [250,null] [103,null] WorkCheck → [147,4]. y=9, a=8 b=4 B=5 K=5 L=4 R=12 p=5 T=45 γ=181
5. projection `stop` {axis: work}

Formed: none. S = interval 5..12, D = interval 1..8, minimum 1, exact both null, **short**.

## 10 — ordinary — exit 0 — 5 lines
1. entry.entry#1 [300,3] [1,0] [0,0] Commit
2. entry.a#1 [299,3] [1,0] [0,0] Commit (zero)
3. entry.b#1 [298,3] [1,0] [0,0] Commit
4. entry.s#1 shl [297,3] [44,1] [0,0] Commit → [253,2]. a=1 b=3 u=7 R=8 p=5 T=20 γ=12. Size ranges: operand 2, 2..0, amount; operand 1, 0..0, zero-test. Stage ranges `[]`
5. projection `result` 0

Formed: F1 = 0.

## 11 — ordinary — exit 2 — 0 lines
The left operand of `and` is a let whose body is an analysis (E4-d, screen of B14). No event, no projection.

## 12 — ordinary — exit 0 — 5 lines
1. d.entry#1 [100,3] [1,0] [0,0] Commit
2. d.a#1 [99,3] [1,0] [0,0] Commit
3. d.b#1 [98,3] [1,0] [0,0] Commit
4. d.n#1 shr near [97,3] [38,3] [0,0] HostStop → [97,3]. a=6 b=2 l=2 R=4 p=5 T=20 γ=6. Phases Quote, WorkCheck, WorkHold, SizePass, FullHold, HostStop, Release; holds_reached [[38,0],[38,3]], holds_released [[38,3]], outstanding_at_stop [38,3], committed_pair [3,0]
5. projection `stop` {cause: power}

Formed: none.
