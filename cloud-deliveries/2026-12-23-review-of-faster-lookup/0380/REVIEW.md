# 0380 · Calls that take turns: review
**PASS WITH NITS.** The main theorem holds as stated, under its stated premises. The one claim the author calls false is false. I found no second false theorem. I found five gaps or omissions in the text, all repairable; `corrections.patch` repairs them.

Words. D is the draft: only self calls in last position are replaced. P is the proposal: every call in last position is replaced. "scc" replaces only inside a group of definitions that reach each other by last calls. R is the sum of open rooms, V the cost of live formed values, L the limit on V+R. "scope" keeps a binding to the end of its activation, "last" drops it after its last read.

## What one can rely on, and for what
- SOURCE (run here). For edition 3 as it stands, which has no store account, replacing all last calls changes none of the compared record members. My machine throws the caller's continuation, bindings and creator away at each such call. Its trace equals the evaluator's on 3,000 own programs and on the author's 3,000.
- SOURCE (run here). The author's table of rooms and peaks is right for his 3,000 programs: every total was recomputed by a separate machine.
- INFERENCE (proof read line by line, steps repaired where noted). With a store account as in his definitions, P never needs more than D at any common event, and answers alike wherever D is not stopped by L.
- Not to be relied on: bytes of a process, speed, a compiled jump, constant memory. The author claims none of these.

## Table of claims
| Claim | Verdict | Reason |
|---|---|---|
| Last position is a flag from the text (T) | true | In 3,000 programs the flag equalled a test on the running continuation at every call. Same places as E3-c gives for a self jump. |
| "Traverse its unfolded occurrence positions" | nit | Needless and exponential: 40 nested `add(x,x)` have 44 sites and 2,199,023,255,551 occurrences in the branch (`shared_child.txt`). Once per written site is enough. |
| V = "sum costs" | gap | "Cost" and L are never defined. His model uses the construction paid; catalogue values cost 0. |
| Room formula is enough | true | My machine asserted occupied places + 1 <= room after each operand, bind and match; never broken. |
| P1: arguments can be moved with one free place | true, one step short | "max(s,t) > k" gives a free place only if the activation's own cell may serve. In fact s >= k+2, since every caller has a parameter. |
| P1: at most k + floor(k/2) moves | true | All 805 layouts, k <= 4, up to 6 places. The 29 with no free place are the k = n layouts with a cycle. |
| P2: same events, prices, visits, activations, ends | true | Read case by case against E3-b and E3-c, and run (below). |
| P2: result's payer is the first caller that is not replaced | true | Planting the other rule fails (`controls.txt`). |
| P3: V'+R'+g' <= V+R+g | true with fresh names | With shared names the sentence "g' = g = c" fails, see 2 below; the total still holds. |
| P3: D passes L, then P gives the same | true | 6,048 sweeps, none different, both replacing arms. |
| P3: below that, "P may refuse or run farther" | true, says too little | It may end in every way, see 1 below. |
| "Same answers and records for all fixed W, C, L" | **false**, as the author says | Verified on his example and on a smaller one. |
| COUNTEREXAMPLES: L12 separates the proposal | only for "all" | f and g there are no cycle, so his scc arm stops at L12 like D. |
| P4: room of a chain <= largest room met | true | Constant for 2, 6, 12, 24 turns in all cases with every edge last. |
| P4: 237, 11, 23 for rooms 7, 5, 11 | true | 10*23+7, maximum, sum. |
| P4: scc variant | incomplete | No bound across groups given, see 3 below. |
| Reserving a group's largest room up front can be worse | true | Zero-turn example: 9 for D, 6 for P, 24 with the reserve. |
| Growing V with constant R | true | His rows for 2, 4, 8, 16 reproduced exactly. |
| "Every paired run strictly reduces peak" | true for his panel only | In my programs the peak was equal in 15,940 of 24,000 pairs, smaller in 8,060, never larger. |

## The false claim, and what he has not seen
His example: main -> f(a,b,c) -> g(b,a,c), rooms 5, 7, 5. At L=12 D stops at `f.callg` (W 8), P returns 2 (W 10). My machine gives the same, and need 17 against 7.
A true pair: main -> f; f(n) = g(n-1) while n > 0, else n; g(n) = f(n). With input 2, D needs L=28, scc 11, all 8. At L=11 D stops and scc returns 0.

1. **A limit on L also ends endless runs.** f(x) = g(x), g(x) = f(x), L=12. D stops for store after 8 events. P runs until the work grant is gone: 20 events for W=20, 200 for W=200. So the end can change into a work stop, and the paid work has no bound but W. In the sweeps P's new ends were returns, failures, work, construction and host stops.
2. **Shared names.** f(x): let a = tuple(x) in g(x); g(x) = tuple(x), scope rule. In D the first tuple is still held, so forming it again grows nothing. In P it is gone, so the event grows by 2. Totals: 2+10+0 against 0+3+2. Why the total holds in general: that value is live in D and not in P, so V' + c <= V. The proof as written needs fresh names (his L-a); with this step it covers both.
3. **The scc variant.** Between two calls that are not last, it meets each group at most once, so its rooms are at most the sum of the groups' largest rooms. Two pairs in a row: 14 against 6, for every length. If one edge of the cycle is not last (a field), there is no group and scc saves nothing: R 24, 56, 104, the same as D; "all" gives 11, 23, 41.

## The cases asked for (`cases.txt`; each agrees with the evaluator)
| Case | Outcome |
|---|---|
| three definitions, 1, 2 and 3 parameters | R 7 for 3, 12 and 24 turns; D 27, 84, 160 |
| 3 and 4 parameters, swapped, one passed twice | R 9 always; two holders of one value stay two |
| parameter never read | no harm; under "scope" it lives until the next turn |
| value held by the outer caller, call in an argument | stays held once; R 11 always |
| call in a subject, or in a field | not last; R grows in every arm |
| stop between two turns (before-quote, hold, commit) | same record; at commit the old bindings and the arguments are both still held |
| exhausted grant | same event refused in both |
| last turn matches no rule | same failure, arguments survive the caller |
| the entry takes turns too | same; no second entry event |
| selection of one occurrence | 3,000 linked samples right, 327 at a visit above 1, 260 at a call |

## Is it enough for a rule of the language?
INFERENCE. For edition 3 without a store account a new sentence is enough: the replacement can't be seen in the members compared here, so it can be left to a compiler. E3-c now says "Jump only to self", and E3-g promises only that a self tail call never meets the frame limit. Both sentences would have to change, which is the owner's decision.
For a rule with L it is enough as the core, not as the whole. Still needed:
1. An adopted store account. The pages L-a to L-e are proposals and are not in this repository.
2. The owner's choice: L counts the new, smaller rooms (ends change below D's need), or the old sum is kept as a number while places are reused (ends stay).
3. "all" or "scc". PROPOSED: all. It is simpler to state, has the smaller bound, and works when a cycle has an edge that is not last.
4. The wording of growth max(0, t-s): no LiveCheck line when it is 0, or a line with 0.
5. What holds at a stop after Commit and before the move, in the record of the store.
6. A new profile name, so that old records keep their meaning.
7. A compiled jump with its checks: moves, cleanup after a storage fault, insufficient room.

**What remains true, exactly.** INFERENCE from the repaired proof; the sets scc and all were also run. Take edition 3, fresh or shared names, scope or last, and one start. Replace any set of last calls that includes the self calls. Then up to the first event at which D is refused for L, both runs have the same events, prices, activations, visits, references and payers. At each of them V'+R' plus growth is at most D's. If D is never refused for L, the runs end alike. Between two calls that are not last, the room of a chain is at most the largest room it meets if all are replaced. V is not bounded.

## Evidence
S is the scratch folder, R0 this folder, `R/shared` the helpers.
- `python3 R0/check.py S/ref-base/ref R/shared 3000` -> `check-3000.txt`: 3,000 records same (1,727 returns, 226 failures, 765 work, 209 construction and 73 host stops), 152,340 events, 31,915 replaced calls, 13,460 of them to another definition.
- `python3 R0/panel.py S/ref-base/ref R/shared DRAW PREDICTIONS 1` -> `panel.txt`: W, C, E, R, V, peak and need equal in all 18,000 runs. The two files come from his archives.
- `controls.txt`: four planted faults, each caught: a call in an initializer taken as last, wrong payer, sequential moves, a group's room reserved up front.
- Compared members: site, visit, activation, phase, debit, reference of what was formed, payers of call arguments, all pending operand frames, structural lines, end. Refused requests, deficits and accesses were not compared.
- Weak spot of my draws: only 240 of 3,000 runs have three or more replaced calls to another definition. His panel covers that better.

## Inputs for the tests
From `cases.py`: 1, 2, 3, 6, 8, 9 (three stops), 10, 11, 11b, 12. With a store account also his L12, L17 and ZERO-TURN-SCC.

## Corrections
`corrections.patch` (checked with `git apply --check`): words and cost; one visit per site; s >= k+2; shared names; other ends below L; the scc bound; the L12 remark. His bindings file must be rebuilt after it.
One simplification, not in the patch: if operands are stacked above the bindings, as the room formula counts them, moving them first to last never overwrites an unmoved one. Then no spare place and no cycles arise (`moves.py`).

## NOT RUN
The two draft images with L (not in the repository, so the peer's text L-a to L-e was not read either; I used the author's words for it). His scripts. Storage faults, cleanup order, compiled code, Windows. An exhaustive enumeration of all small programs.

Lessons: test "last position" on the running continuation, not on the text; two independent definitions of one notion catch what a rerun can't.
New ideas: let edition 3 permit the replacement of any last call now (records unchanged) and decide the store account separately.
