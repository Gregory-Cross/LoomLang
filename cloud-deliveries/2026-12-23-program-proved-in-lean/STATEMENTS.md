# What the frozen statements say, and what stands beside them

SOURCE for the frozen text: `STATEMENTS.md` in dot-deliveries/2026-12-23-DOT-0352-A-PROGRAM-PROVED-FOR-EVERY-INPUT on the branch dot/0352-a-program-proved-for-every-input. The program is parity(n) = case compare(n,1) of order { 0 => 0; 1 => 1; else => parity(sub(n,2)) }.

## The five frozen statements, read as a mathematician would

| Frozen | What a reader may take from it | What it says |
|---|---|---|
| `admitted` | the program is accepted | Only the check on the text of the program. The other checks before entry (the input, the screen, the schedule) are not in it. Beside it: `Parity.enters`, all checks, for every n. |
| `computes n` | the body returns n mod 2 at `price n` | Just that, beside any balance and in any context. Good as it is. |
| `correct n` | with a sufficient grant the program returns n mod 2 at the price `fullPrice n` | (a) some grant lets the run finish at this price; (b) *every* run with a covering grant returns n mod 2. |
| `workShort`, `constructionShort` | one unit less and the run is cut | *Every* run with that grant is cut. |

**Is existence proved?** Yes, but not where one looks for it. (b) and the two last statements begin with "for every run o with this grant" and would be true if there were none. The text proves for every program that there is exactly one run (`run_exactly_one`), so nothing is assumed; the frozen statements don't show it. In (a) the grant that is enough isn't named either.

**Three more gaps, none a mistake.** 
- They speak of grants that cover the price, and of two grants just below it. They are silent on all others, for example less work and more construction.
- "Cut" doesn't say for want of what. One would expect: work, if work was reduced.
- `W − 1` is subtraction cut off at 0. With a price component 0 it would mean "the same grant". The author saw this and has the positivity as separate lemmas.

**"Its exact price as a formula in the input"** is, in the frozen text, a recursion that goes along with the program. It is exact, and one can't read it.

## The statement beside it

`Returns P x v p` in `lean/Proved/General.lean`: for **every** grant k there is **exactly one** outcome o; if k covers p in both kinds, then o returns v, its events cost p together, and k − p is left; otherwise o is a cut, and the kind it names is one in which k lies below p.
- `Parity.whole`: for every natural n, `Returns program n (n mod 2) (fullPrice n)`. The frozen statements follow from it.
- `Parity.not_a_number`: on every input that is no natural, `Returns program x none (6,0)`. So nothing is left open on any input.
- `Parity.fullPrice_sum`: with m = ⌊n/2⌋ and bits(j) the number of binary digits of j (bits(0) = 1), the work is 28 + Σ over j = 1…m of 5a + 14 + 4(bits(2a+6) + bits(2a+8)), where a = bits(j) + 1. So n and n + 1 cost the same for even n.
- `Parity.construction_closed`: for n ≥ 2 the construction is m·bits(m) + 3m + 3 − 2^bits(m); it is 2 for n = 0 and n = 1.
- `Parity.work_bound`: the work is at most 28 + m(5L + 19 + 4(bits(2L+8) + bits(2L+10))), L = bits(m).

All frozen names and statements stay word for word. `computes` and `correct` passed with the author's own proofs. The drafts broke at `testPrice_C` (a `split` that doesn't see through the local definitions of the quote) and at the two short grants (`omega` got a component of a pair that was not reduced); the statements were true.

## Three wrong versions of each program

"Refuted" means: Lean proves that the statement, read for this program, is false. "Proof breaks at" was found by planting the change into the file (`lean/check.py`).

| Program | Change | Refuted on | Because | Proof breaks at |
|---|---|---|---|---|
| parity | 1 ⇒ 0 | 1 | returns 0, at the right price (28,2) | `computes`, case n = 1 |
| parity | sub(n,1) | 2 | returns 1, at (83,5) instead of (84,5) | `computes`, case n + 2 |
| parity | else ⇒ n | 2 | returns 2, at (27,2) | `computes`, case n + 2 |
| parity | sub(sub(n,1),1) | 2 | returns 0, which is right, at (107,6) instead of (84,5) | not planted |
| sum | begins at field 1 | ⟨7⟩ | returns 0 | `any_tuple` |
| sum | goes on while i ≤ length | ⟨⟩ | returns none | `go_computes`, end of the tuple |
| sum | i is not raised | ⟨7⟩ | still running when (300,30) is spent; the claimed price is (128,10) | `go_computes`, next field |

The statements on a short grant alone don't catch the first of these: its price is right. The fourth has only the price wrong. So both halves of the statement are needed.

## What `Programs/` proves already

SOURCE reference/lean/E3/LoomE3/Programs at e907dbfa. `Sum`: on every n the sum 0 + … + n; no tuple is read. `Gcd`: on every pair of naturals the greatest common divisor. `Search`: the first position of x in a list made of nested cases, and one failing input. Each has an exact price, by a recursion along the program, in the form of the frozen `correct`. None has: existence of the run in the statement, one unit less, a closed formula or a bound for the price, a tuple of any length, the other inputs, or a wrong version. Since the greatest common divisor is there, the second program here is the sum of a tuple.
With `returns_of_price` each of the three gives the full statement in one line: `Sum.whole`, `Gcd.whole`, `Search.whole` in `lean/Proved/Examples.lean`.

## Lemmas that were missing for every program (`lean/Proved/General.lean`)

PROPOSED for the text, with the place each would go:
- `cut_iff_short`: where a price exists, a run is cut exactly if its grant doesn't cover it; for every schedule. (Allowance.lean, after `finishes_iff_covers`; the author's `insufficient_cuts` is the special case of a smaller grant without a schedule, and its draft proof passes.)
- `cut_axis`: the kind that a cut names is one in which the grant lies below the price. (Refused.lean, after `refused_below_price`.)
- `price_work_pos`: every price has at least one unit of work. (Allowance.lean)
- `Returns`, `returns_of_price`, `program_returns_whole`, `Returns.unique`, `one_work_less`, `one_construction_less`. (end of Rules.lean)
- `runFor`, `runFor_ends`, `returns_of_computed`, `not_returns_of_cut`: concrete runs computed by Lean's kernel. `run` itself is defined by a well-founded recursion, on which the kernel makes no headway. (Total.lean; Checks.lean could then hold whole runs.)
- `bits_double`, `sum_bits` and `compareQuote_cons`: digits of 2j + r, digits of 1, …, m together, the construction of a comparison. (Width.lean)
