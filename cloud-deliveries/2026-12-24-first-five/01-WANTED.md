# What I would want proved of programs 01 to 05

PROPOSED. Written 2026-12-24T15:43:26Z, before I opened `dot/0617-the-first-five-programs-proved`. I had read the five programs, their pages and stored answers, the price table and the rules of `reference/lean/E3` (with its older proofs of two *other* sums), and the reports named in the task.

## The same frame for all five

P is the program **of the shelf's file**, not a copy typed into Lean. An *input* is any value at all: a number, a tuple, a case, nested as you like. An *allowance* is any pair (work, construction).

For every input x there is one answer f(x) and one price p(x), both written as formulas that a reader can compute, and

1. with an allowance that covers p(x) in both kinds the run returns f(x), pays exactly p(x), and there is no other run;
2. with any other allowance the run is refused. It returns nothing, so no wrong number either, and the kind that it names is one that was too small;
3. a run that the host interrupts gives no value; under any schedule no value other than f(x) comes out;
4. each input that the edition admits is let in. (Values that no document can write, as a case with number 7 of a choice of two, are refused before entry. The theorem may speak of them, but should say so.)

In Lean: `Returns P x (f x) (p x)` for **every** `x : Value`, and `P.enters none x = true` for every x with `x.ok P`. A theorem on numbers alone is not enough: a visitor types a tuple into program 01 in the first minute.

`none` below is the built-in `option.0(⟨⟩)`. h(x) is the number of binary digits of a number and 1 for everything else; a = h(x).

## The five

| | The sentence for a visitor | f(x) | p(x), work / construction |
|---|---|---|---|
| 01 | Give it any number and it gives back that number plus 2; give it anything else and it says `none`, never a number. | x + 2 for a number; else `none` | number: 5 + a + 3(m + 1) + 4·bits(2(a + 4)) / bits(x + 2), with m = max(a, 2). Else 7 / 0 |
| 02 | It gives back the larger of your number and 6: never less than either, and always one of the two. | max(x, 6); else `none` | number: 11 + a + 4·bits(2(a + 5)), and 6 more if a = 3 / 2. Else 8 / 0 |
| 03 | For n it gives 1 + 2 + … + n, which is n(n + 1)/2, for every n and not only small ones; only a too small allowance can stop it. | n(n + 1)/2; else `none` | a sum over the calls, and a bound in closed form. n = 0: 30 / 2. Else 8 / 0 |
| 04 | It adds up all numbers of a tuple, each as often as it stands there; the empty tuple gives 0. If one entry isn't a number, or the input is no tuple, it says `none` and not the sum of the rest. | the sum; `none` if an entry is no number or x is no tuple | a sum over the positions, and a bound. Empty: 33 / 3. No tuple: 10 + h(x) / 0 |
| 05 | From `option.1(v)` it takes out v, whatever v is; for everything else it gives 0. | v, else 0 | always 4 / 0 |

## Things a name could hide

- **01, 02, 03**: "for every number" must not stand under a name that says "every input".
- **02**: `max` should be the ordinary one, or its two properties said: at least x and 6, and equal to one of them. The equal case x = 6 goes through the other branch.
- **03**: the sum must be said as n(n + 1)/2 or as a sum anybody recognises, not as a recursion that copies the program.
- **04**: the program adds from the right. With an entry that is no number the answer must be `none` wherever the entry stands. The price then is another one than for numbers, since adding to `none` costs h + h + 1.
- **05**: the answer 0 doesn't tell whether the input was `option.1(0)` or didn't fit. A page shouldn't say more. "Everything else" contains `option.0(⟨⟩)`, cases of other choices, numbers and tuples.
- **Too small an allowance**: "it is refused" should say more than "no value was proved": the outcome is `cut`, and `cut` names the kind that was short. If both are short it says work.
- **A program that never gets far enough** would make "whenever it returns, the answer is right" true and empty. So the return must be in the statement.

## Prices from these formulas

To compare with the evaluator later. (Two that I first worked out by head were wrong; these are computed from the formulas.) 01: x = 4 → 36 / 3; x = 0 → 31 / 2; a tuple → 7 / 0. 02: x = 6 → 40 / 2; a tuple → 8 / 0. 05: 3 → 4 / 0.
