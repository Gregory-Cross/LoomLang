# What a set for the seven operations must show

INFERENCE · Written from the page alone, before any of the pieces was opened. The page is dot/0430 `page/` with `PAGE.patch` of claude/cloud-2026-12-23-page-and-design. FREEZE.txt holds the digests and the time. Later finds go into LATER.md and not here.

A line has a key, what must be seen, and the place on the page. *Seen* means: an evaluator that breaks the sentence writes other bytes for some start. `*` in a key stands for each member of the list behind it. x, y, a, b, m, R, T, p, W, C, S, D are those of EDITION.md.

## O · What each operation gives (E4-b, first table)

| Key | To be seen |
|---|---|
| O.mul | xy with both factors above 1 |
| O.mul0 | a factor zero gives a formed 0, on the left and on the right |
| O.div | ⟨q,r⟩ with q > 0 and r > 0 |
| O.div-exact | r = 0 and q > 1 |
| O.div-q0 | a = b and x < y: the funded row gives q = 0, r = x |
| O.div-by1 | y = 1 |
| O.div-short | a < b gives ⟨0,x⟩, two formed numbers |
| O.div0 | y = 0 gives ⟨0,x⟩ |
| O.div00 | 0 divided by 0 |
| O.shl | x·2^y with x, y > 0 |
| O.shl-x0 | 0 shifted left by y > 0 is 0 |
| O.shl-y0 | shifted by 0: an equal value, formed anew |
| O.shr | ⌊x/2^y⌋ with 0 < y < a |
| O.shr-y0 | shifted right by 0 |
| O.shr-near0 | y ≥ a in the near row gives 0 |
| O.shr-far | far row gives 0 |
| O.and, O.or, O.xor | digit by digit, all four pairs of digits in one start |
| O.and-uneven, O.or-uneven, O.xor-uneven | a ≠ b, each with the longer one left and right |
| O.and-cut, O.xor-cut | the result is narrower than R |
| O.xor-same | x xor x = 0 |
| O.order.* | left and right are not exchanged: divmod, shl, shr |
| O.again | equal operands and equal results are formed anew |

## K · Wrong kinds (E4-b)

| Key | To be seen |
|---|---|
| K.*.left, K.*.right | for each of the seven a tuple or a case on that side gives none |
| K.h-tuple, K.h-case | a tuple counts 1, however wide; a case counts 1 |
| K.h-number | the number beside it counts its width |
| K.none | the result is the admitted none, with its installed or its pool name, paid, and forms nothing |
| K.zero-divisor | tuple divided by 0 is a wrong kind, no division by zero |
| K.route | the route is the name of the row |
| K.both | both operands no numbers |

## P · Prices (table E4-b)

For each row: mul, div0, short, funded, shl, near, far, and, or, xor, wrong kind.

| Key | To be seen |
|---|---|
| P.*.w | one start pays exactly w = W and returns, one with W = w−1 is refused |
| P.*.c | the same for c = C and C = c−1 (not for the wrong kind: c = 0 can't be refused) |
| P.*.parts | R, T, p, γ, α, a, b in Quote; K and L for short and funded |
| P.*.p-edge | the two widths where p steps from one value to the next: 2(…+2) = 2^k−2 and 2^k. For div0 p is shown and not paid |
| P.*.uneven | a ≠ b, so that a and b can't stand for each other |
| P.mul.c | equal widths with c = a+b−1 and with c = a+b |
| P.shl.x0 | c = 1 for x = 0 although a+y is more |
| P.shl.U | R uses the greatest amount of width b, not y |
| P.near.L | R uses the least amount; b = 1 has L = 0 |
| P.near-far | b = bits(a) is near, b = bits(a)+1 is far |
| P.near.R1 | a−L < 1 gives R = 1 |
| P.near.c1 | a−y < 1 gives c = 1 |
| P.funded.K1, P.funded.K2 | a = b, and a > b |
| P.funded.b1 | b = 1, y = 1 |
| P.headers | two starts with equal widths and other digits have one w |

## Q · Row chosen (E4-b)

| Key | To be seen |
|---|---|
| Q.zero-mark | b = 1: `zero-mark` with 0 and with 1 |
| Q.width | b ≥ 2: `validated-width` |
| Q.computed-zero | a formed zero as divisor takes divmod.zero |
| Q.a-is-b | a = b is funded, a = b−1 is short |
| Q.x0-short, Q.x0-funded | x = 0 with y ≥ 2 is short, with y = 1 is funded |

## H · Phases and refusals (E4-b)

| Key | To be seen |
|---|---|
| H.sized.commit, H.paired.commit, H.workonly.commit | the phases of a paid event, for all nine sized rows, both paired rows, a wrong kind |
| H.*.work | the refused WorkCheck of each row |
| H.*.constr | the refused ConstructionCheck of each sized row, the refused PairCheck of div0 and short |
| H.both | both fail in a PairCheck: the stop is for work, both deficits are given |
| H.sized-both | both fail in a sized row: no SizePass is reached |
| H.C0 | the size pass runs at C = 0 |
| H.far | the far row: `header_size`, no SizePass, `null` in Quote, `[]` in Stage |
| H.nothing-paid | after a refusal the pair left is the pair before |
| H.wrong-deficit | a refused wrong kind has [w−W, 0] |

## S · S and D of a refused WorkCheck (E4-b)

| Key | To be seen |
|---|---|
| S.mul.min1, S.mul.set, S.mul.one | {1,m} with m > 1; {a+b−1,a+b}; a = b = 1 gives {1} |
| S.funded.b1, S.funded.wide | a+4..a+4; 5..R |
| S.shl.wide, S.shl.11, S.shl.point | a ≥ 2; a = b = 1; a = 1 and b ≥ 2 |
| S.near, S.near.b1, S.far | with a ≥ 2 and b ≥ 2; b = 1; 1..1 |
| S.and.set, S.and.interval | a = b; a ≠ b |
| S.or, S.xor.set, S.xor.interval | {m}; a ≠ b; a = b |
| S.add.*, S.sub.* | the inherited shapes, under the new profile |
| D.kind | D has the kind of S |
| D.sufficient, D.short, D.undetermined | each class, for a set and for an interval |
| D.once | a set whose images fall together has the number once |
| D.merge | point and lower end both 0: one interval |
| D.point | the point stays when only the point is 0 |
| D.neighbours | 0 and 1..2 stay two |
| D.exact | exact_width and exact_deficit, also of an interval with equal ends |
| D.requested | [w,s] in the event if S has one number, else [w,null]; [w,null] in Quote |
| D.deficits | [w−W, d] and [w−W, null] |
| D.expression.* | the text of `symbolic_deficit` for each of the seven, with the profile's name |

## Z · Certified stop of shl (E4-b)

| Key | To be seen |
|---|---|
| Z.edge | b = bits(W)+2 is certified, b = bits(W)+1 is not |
| Z.requested | [null,null] twice; `e4_price` has only a, alpha, b, route |
| Z.a2, Z.a1 | the ends as expressions; for a = 1 with the point 1 |
| Z.image0 | an end whose image is 0: C large; at 2^power+plus = minus+C and one more |
| Z.C | C added to `minus`, also at C = 0 |
| Z.minimum.* | a plain point; 0; an expression |
| Z.class.* | sufficient, short, undetermined by the meant numbers |
| Z.deficits | [null,d] and [null,null] |
| Z.small | a certified stop with W = 0 and with W = 1 |
| Z.x0 | the zero mark of x isn't used |

## R · Digits read (table E4-b)

| Key | To be seen |
|---|---|
| R.add, R.sub | both ranges 0..v−1, in both passes; no `accesses` |
| R.mul.size, R.mul.emit, R.mul.zero | whole widths; min(v,c)−1; a factor 0 against a wide one, both sides |
| R.funded, R.funded.q0 | three ranges; `subtract` only if q > 0 |
| R.short | dividend only, in Stage only |
| R.div0 | no member |
| R.shl.a1, R.shl.a2 | `zero-test` only at a = 1 |
| R.shl.copy, R.shl.x0 | 0..a−1; none if x = 0 |
| R.near, R.near.none | y..a−1; none if y ≥ a |
| R.far | [] in Stage |
| R.bits.size | from min(t,v)−1 down to c−1, for `and` with t = min(a,b), for or/xor with t = m |
| R.bits.none | an operand narrower than c has no range in the size pass (or, xor with a ≠ b) |
| R.bits.emit | 0..min(c,v)−1 |
| R.bits.cut | c < R for `and` and `xor`: ranges end at c−1 |
| R.compare.first, R.compare.equal, R.compare.width | to the first difference; to 0; none |
| R.names | a range names its operand by position and name, also if both are one value |
| R.wrong | no member for a wrong kind |

## N · Names (E4-c)

| Key | To be seen |
|---|---|
| N.div3 | quotient k, remainder k+1, tuple k+2, for short and funded. OWNER UNDECIDED |
| N.next | the formation after a division has k+3 |
| N.div0 | one number is used; first slot is the canonical zero, second the dividend's name |
| N.div0-nopool | the same if the pool has no zero, and then no `canonical_zero` |
| N.div0-then | a value taken out of ⟨0,x⟩ keeps its name |
| N.zero | a formed zero has a formed name, with a zero in the pool |
| N.wrong | a wrong kind uses no number |
| N.twice-read, N.twice-formed | one child in both places: the same name twice; fresh names |
| N.none | the none of the pool under its label; else installed |

## I · Interruptions (E4-e)

| Key | To be seen |
|---|---|
| I.before.*, I.hold.*, I.commit.* | for a sized, the far, a paired row and a wrong kind of the seven |
| I.hold.route | the seven have route unreached; add and sub keep theirs |
| I.commit.names | after a stop at the Commit of a division the three names are in the line, and it is paid |
| I.refused-first | a refusal comes before the hook |
| I.unreached | a visit that is not reached has no effect |
| I.second-visit | a hook at visit 2 |
| I.cuts | open analyses are cut, innermost first |

## B · Before entry (E4-a, E4-d)

| Key | To be seen |
|---|---|
| B.screen.*.left, B.screen.*.right | for each of the seven an analysis as operand: exit 2 and no line |
| B.screen.let | the same at the end of a chain of lets |
| B.screen.dead | at a site that isn't live the start runs |
| B.old-profile | each new name under a3a-pair and a3b-pair is a document error |
| B.member | a top-level `divmod` is a document error |
| B.unknown | an unknown operation is a document error |
| B.nopool | a division needs no zero in the pool |
| B.manifest | `meaning_manifest` is there |

## E · Order of events and surroundings (E4-b, E3)

| Key | To be seen |
|---|---|
| E.left-first | the left operand is evaluated first |
| E.left-stops | a stop in the left operand: the right one isn't reached |
| E.right-stops | a stop in the right operand: the operation isn't reached, the pending frame has the left one |
| E.unmatched | an unmatched call as operand: the operation isn't reached |
| E.shared | one child in both places: reached and paid twice |
| E.pending | each new name as `event` in `pending_primitives` |
| E.nested | the seven inside each other, in a call, a rule, a branch, a let |
| E.kinds | result_source: constructed-product, formed-tuple, constructed-shift, constructed-bits, admitted-none |
| E.observer | both observers; the selected event is one of the seven, paid and refused |
| E.result | ⟨q,r⟩ as the answer, with its accesses |

## G · Edges of the numbers

| Key | To be seen |
|---|---|
| G.01 | 0 and 1 on both sides of each operation |
| G.power | 2^k−1, 2^k, 2^k+1 on both sides |
| G.word | widths 31, 32, 33, 62, 63, 64, 65 (machine words of the usual implementations) |
| G.wide | several words, with carry and borrow over whole words |
| G.price | a price above 2^31 and above 2^63 that is refused |
| G.amount | an amount above 2^64 for shr (far) and for shl (certified) |
| G.grant | a grant above 2^64 |

## X · What no start can show

INFERENCE

1. **Limits of a build** and what is said about them (E4-e): they are said outside the record, and such a run is counted neither way. Only that a runner treats it as incomplete can be tried.
2. **No room for the buffer** of a division (E4-e, OWNER UNDECIDED): no document takes storage away. It needs a hook in the implementation.
3. **What a program really reads**: the ranges are those of the schedule, "whatever a program really reads". So neither a second reading, nor a reading left out, nor whole words can be seen.
4. **How often** a range is swept and in which order single digits come: "It does not say how often", "record order, not a temporal order".
5. **The steps of a division** themselves: only their number is in the price, and it depends on widths alone. That steps are skipped can't be seen.
6. **The order in which a division fills its storage**; only the order of the names is seen. "No stop is possible between them".
7. **T is enough working space**: the record shows T, not the use.
8. **Nothing is kept about a dead value**: unseen while no line may ask for it. The other half, that its name may stand in a line, can be seen.
9. **An implementation knows a zero by its name and is right by chance**: seen only through a computed zero (Q.computed-zero).
10. **What a quote uses**: only through starts with equal headers and other digits (P.headers). That a digit was looked at and not used can't be seen.
11. **`mul` and equal prices of `or` and `xor`** as separate rules: if two rows have one formula, a start shows the number and not which formula gave it.
12. **S of `divmod.funded` may have more numbers than occur**: the interval is seen, the superfluous numbers aren't.
13. **Why-paragraphs, integers, time**: add no rule.
14. **Words of a refusal** of a document: not fixed (E3-d). Only the exit and that no line is written.
