# The delivery, compared with what I wanted

SOURCE, read and run here, unless marked. The delivery is `dot/0617-the-first-five-programs-proved` at `76254c2a`; its files for edition 3 build here, on Lean's three axioms.

## Verdict: the mathematics is right, and nothing false is said

For each program it has two theorems on **every** input, wrong kinds too:

- `whole`: `Returns program x (answer x) (price x)`. Unfolded: for every allowance there is one run and no other. If the allowance covers the price in both kinds, the run ends in the answer, pays exactly the price and leaves the rest. If not, it is cut, and the kind named is one that was too small.
- `answer_run`: any run, under any schedule, that returned a value returned the answer.

| | `answer`, unfolded | As I wanted it? |
|---|---|---|
| 01 | n + 2; else `option.0(⟨⟩)` | yes |
| 02 | max(n, 6); else none | yes |
| 03 | `total n`, a recursion like the program's own; `twice_total` says 2 · total n = n(n + 1); else none | yes, but the reader has to join two theorems |
| 04 | `sumFields`, added as Loom adds; `natural_sum` and `nonnatural_none` say what that is; else none | yes, likewise |
| 05 | v for `option.1(v)`, whatever v is; else 0 | yes |

## Does a statement promise less than its name?

- **`answer_run` does, for a visitor.** "If it returned" says nothing on a run that is refused or interrupted. Only `whole` speaks of a small allowance, and only without a schedule. Nothing joined the two.
- **Which inputs are let in isn't said.** The audit shows that each *program* is admitted, not that every proper *input* is.
- No theorem on numbers alone hides under a name that says "every input".
- Its page leads with `answer_run`, so with the weaker of the two.
- Its report says openly that no fault that builds was tried, and calls itself PARTIAL for that.

## What a visitor gets who gives too small an allowance

The run pays its steps until one can't be paid, stops there and says which kind ran short. It returns nothing: no wrong number, and no `none` either. That is a theorem in the delivery (inside `Returns`), and the README now says it in words. On the evaluator, 111 inputs: each with 1 work less than the price, and 64 of them also with 1 construction less (the others need none). All 175 runs stopped, for the right kind.

## What I changed

| | Delivery | Now |
|---|---|---|
| Files | ten for each edition, besides audit and reader | one for edition 3, `Shelf/First.lean`; a short one for edition 4 |
| Lines, programs and proofs | 297, and 297 again | 262, and 57 |
| 03 | a recursion, and a theorem on it | `n * (n + 1) / 2` stands in the answer |
| Runs under a schedule | `answer_run` five times | `Behaves.any_run` once, for every program: the answer at the price, or refused for a kind that was short, or interrupted |
| Inputs let in | not said | `enters`, for each program |
| Prices | sums of quotes | the audit has formulas in the digits for 01, 02 and 05; for 03 and 04 a recursion with its terms added up |

**What could go:** the equations on `program.value` (`main_value`, `sum_value`, `answer_value` and so on), since `whole` already gives the answer of every run; `field_kinds`; names for single expressions. **What is common** went to the common place: `any_run` and `cast` into `Shelf/ProofTools.lean`. I rewrote the proofs rather than cutting them. The ideas are the delivery's, above all the split of the tuple into what is behind and what is ahead.

I had wished for a bound in closed form for the prices of 03 and 04. Neither version has one. The recursion gives the exact price for any single input.

## One version, or two?

**One is enough.** Edition 4's own text already had a theorem, `Edition3.same_runs`: a program of edition 3 has the same runs there. But it speaks of a *copy* of edition 3's definitions, which a script compares with the original, so no proof about the original could use it.

`Shelf4/Carry.lean` says it of the original: `same_runs` (same end, balances, events and prices, with any allowance and schedule), `Behaves.carry` (same behaviour at the same price) and `returned_back` (what a run returns on edition 4, a run returns on edition 3). It isn't small: 323 lines, a third of them definitions that rename one thing each. In return it serves *every* program of edition 3: that the yes of 06 is right on edition 4 is now an example of four lines, and the theorems on 07 to 14 can be had the same way.

INFERENCE, not tried: a cheaper way would be edition 4's `borrow`, which reads the text of `First.lean` again with other names. It would carry only what is borrowed, and say nothing about programs in general.
