# Summary of the twelve runs (by hand)

Pairs are [work, construction]. "Before" is `balances_before`. "Last phase" is the member `phase`. Every visit is 1 unless said. Paid events have deficits [0,0] and last phase Commit. Fk means ["formed",k]. Z means ["canonical","natural-zero"].

## 01 · ordinary · exit 0 · 5 lines
| Event | Site | Before | Requested | Phase |
|---|---|---|---|---|
| entry | d.entry | [300,5] | [1,0] | Commit |
| local | d.a | [299,5] | [1,0] | Commit |
| literal | d.b | [298,5] | [1,0] | Commit (reference Z) |
| mul.natural | d.m | [297,5] | [54,1] | Commit; settled [243,4] |

mul: a=3 b=1 R=4 p=4 T=32 γ=14. Size ranges: op1 0..2, op2 0..0; Stage ranges: op1 0..0, op2 0..0. Formed: F1=0. Projection: `result` 0.

## 02 · linked-exact · exit 0 · 7 lines
| Event | Site | Before | Requested | Phase |
|---|---|---|---|---|
| entry | d.entry | [400,30] | [1,0] | Commit |
| local | d.a | [399,30] | [1,0] | Commit |
| literal | d.b | [398,30] | [1,0] | Commit |
| divmod.funded | d.q | [397,30] | [128,7] | Commit; settled [269,23] |
| literal | d.i | [269,23] | [1,0] | Commit |
| get.inside | d.g | [268,23] | [3,0] | Commit; settled [265,23] |

divmod: a=4 b=3 B=4 K=2 L=3 p=5 R=8 T=44 γ=69. Ranges: dividend 3..0, compare 2..0, subtract 0..2. Formed: F1=2 (quotient), F2=3 (remainder), F3=⟨2,3⟩. get hands on F2; PositionCheck has one access. Projection: `result` 3, `selected_debit` [128,7], `available` [269,23].

## 03 · ordinary · exit 0 · 6 lines
| Event | Site | Before | Requested | Deficits | Phase |
|---|---|---|---|---|---|
| entry | d.entry | [100,0] | [1,0] | [0,0] | Commit |
| literal | d.f | [99,0] | [1,0] | [0,0] | Commit |
| local | d.a | [98,0] | [1,0] | [0,0] | Commit |
| literal | d.b | [97,0] | [1,0] | [0,0] | Commit |
| shr.natural far | d.s | [96,0] | [26,1] | [0,1] | ConstructionCheck |

shr: a=3 b=5, bits(a)=2 < 5, so far. R=1 p=4 T=16 γ=1. Fragments: Quote (with `header_size`), WorkCheck (passed), WorkHold [26,0], ConstructionCheck, Release [26,0]. No SizePass. Settled [96,0]. By table S = interval 1..1, D = interval 1..1, short; but the record writes **none** of this, since the WorkCheck passed. Nothing formed; the tuple isn't reached. Projection: `stop` axis construction.

## 04 · linked-exact · exit 0 · 7 lines
| Event | Site | Visit | Before | Requested | Deficits | Phase |
|---|---|---|---|---|---|---|
| entry | d.entry | 1 | [33,2] | [1,0] | [0,0] | Commit |
| *analysis-enter* | d.c | 1 | available [32,2] | | | |
| local | d.a | 1 | [32,2] | [1,0] | [0,0] | Commit |
| local | d.a | 2 | [31,2] | [1,0] | [0,0] | Commit |
| xor.natural | d.s | 1 | [30,2] | [37,null] | [7,null] | WorkCheck |
| *analysis-subject-cut* | d.c | 1 | available [30,2] | | | |

xor: a=b=4 R=4 p=5 T=20 γ=5. S = interval 1..3. D = interval 0..1. minimum 0, both exact null, **undetermined**. Not certified. Nothing formed. Projection: `stop` axis work, `selected_debit` [1,0], `available` [30,2] (after the second read of d.a).

## 05 · ordinary · exit 0 · 5 lines
| Event | Site | Before | Requested | Deficits | Phase |
|---|---|---|---|---|---|
| entry | d.entry | [12,1] | [1,0] | [0,0] | Commit |
| local | d.a | [11,1] | [1,0] | [0,0] | Commit |
| literal | d.b | [10,1] | [1,0] | [0,0] | Commit |
| shl.natural, certified stop | d.m | [9,1] | [null,null] | [null,null] | WorkCheck |

a=1 b=6, bits(9)+2=6 ≤ 6: certified, power 5. S = point 1 and interval {minus 0, plus 1, power 5}..{minus 1, plus 1, power 6} (33..64). D = point 0 and interval {1,1,5}..{2,1,6} (32..63). minimum 0, **undetermined**. Nothing formed. Projection: `stop` axis work.

## 06 · linked-exact · exit 0 · 5 lines
| Event | Site | Before | Requested | Phase |
|---|---|---|---|---|
| entry | d.entry | [200,9] | [1,0] | Commit |
| local | d.a | [199,9] | [1,0] | Commit |
| literal | d.b | [198,9] | [1,0] | Commit |
| divmod.short | d.q | [197,9] | [64,6] | Commit, then stop after commit; settled [133,3] |

a=2 b=4 K=1 L=2 R=6 p=5 T=40 γ=12. Formed: F1=0, F2=3, F3=⟨0,3⟩. `terminal` has commit and stop. Projection: `stop` cause power, `selected_debit` [64,6], `available` [133,3].

## 07 · ordinary · exit 0 · 14 lines
| Event | Site | Visit | Before | Requested | Phase |
|---|---|---|---|---|---|
| entry | d.entry | 1 | [300,60] | [1,0] | Commit |
| literal | d.u | 1 | [299,60] | [1,0] | Commit |
| literal | d.u | 2 | [298,60] | [1,0] | Commit |
| sub.natural | d.s | 1 | [297,60] | [37,1] | Commit (F1=0) |
| *let-extension* | d.l | – | available [260,59] | | |
| local | d.a | 1 | [260,59] | [1,0] | Commit |
| local | d.v | 1 | [259,59] | [1,0] | Commit (F1) |
| divmod.zero | d.q | 1 | [258,59] | [8,3] | Commit (F2=⟨Z,x⟩) |
| literal | d.k | 1 | [250,56] | [1,0] | Commit |
| local | d.k2 | 1 | [249,56] | [1,0] | Commit (F1) |
| tuple.form | d.w | 1 | [248,56] | [6,3] | Commit (F3=⟨2,0⟩) |
| length.tuple | d.r | 1 | [242,53] | [3,2] | Commit (F4=2) |
| tuple.form | d.g | 1 | [239,51] | [6,3] | Commit (F5); settled [233,48] |

divmod.zero: a=3 b=1 R=3 p=4 T=0 γ=1, method zero-mark. No `canonical_zero` in `start_context`. Formed: F1=0, F2=⟨0,7⟩ (slots Z and "x"), F3=⟨2,0⟩, F4=2, F5=⟨⟨0,7⟩,2⟩. Projection: `result` "⟨⟨0,7⟩,2⟩".

## 08 · ordinary · exit 0 · 8 lines
| Event | Site | Before | Requested | Phase |
|---|---|---|---|---|
| entry | d.entry | [100,10] | [1,0] | Commit |
| local | d.a1 | [99,10] | [1,0] | Commit |
| tuple.form | d.t | [98,10] | [4,2] | Commit (F1=⟨3⟩) |
| local | d.a | [94,8] | [1,0] | Commit |
| or.wrong-kind | d.o | [93,8] | [4,0] | Commit (["builtin","none"]) |
| call | d.c | [89,8] | [1,0] | Commit; settled [88,8] |
| *rule-selection* | d.c | available [88,8] | | unmatched, different-tag |

Formed: F1 only. Projection: `failure` of f, `arguments` ["option.0(⟨⟩)"].

## 09 · ordinary · exit 0 · 5 lines
| Event | Site | Before | Requested | Deficits | Phase |
|---|---|---|---|---|---|
| entry | d.entry | [150,4] | [1,0] | [0,0] | Commit |
| local | d.a | [149,4] | [1,0] | [0,0] | Commit |
| literal | d.b | [148,4] | [1,0] | [0,0] | Commit |
| divmod.funded | d.q | [147,4] | [250,null] | [103,null] | WorkCheck |

y=9. a=8 b=4 B=5 K=5 L=4 p=5 R=12 T=45 γ=181. S = interval 5..12, D = interval 1..8, minimum 1, both exact null, **short**. Nothing formed. Projection: `stop` axis work.

## 10 · ordinary · exit 0 · 5 lines
| Event | Site | Before | Requested | Phase |
|---|---|---|---|---|
| entry | entry.entry | [300,3] | [1,0] | Commit |
| local | entry.a | [299,3] | [1,0] | Commit (Z) |
| literal | entry.b | [298,3] | [1,0] | Commit |
| shl.natural | entry.s | [297,3] | [44,1] | Commit; settled [253,2] |

a=1 b=3 u=7 R=8 p=5 T=20 γ=12, not certified. Size ranges: op2 2..0 amount, op1 0..0 zero-test. Stage `digit_ranges` []. Formed: F1=0. Projection: `result` 0.

## 11 · ordinary · exit 2 · 0 lines
The left operand of d.n is a let whose body d.c is an analysis. The document is right and has no ground, so the screen of B14 stops it. No event, no projection.

## 12 · ordinary · exit 0 · 5 lines
| Event | Site | Before | Requested | Deficits | Phase |
|---|---|---|---|---|---|
| entry | d.entry | [100,3] | [1,0] | [0,0] | Commit |
| local | d.a | [99,3] | [1,0] | [0,0] | Commit |
| literal | d.b | [98,3] | [1,0] | [0,0] | Commit |
| shr.natural near | d.n | [97,3] | [38,3] | [0,0] | HostStop |

a=6 b=2 l=2 R=4 p=5 T=20 γ=6. Phases Quote, WorkCheck, WorkHold [38,0], SizePass (op2 1..0 amount), FullHold [38,3], HostStop, Release [38,3]. Settled [97,3]. `primitive` all "unreached". Nothing formed, nothing paid. Projection: `stop` cause power.
