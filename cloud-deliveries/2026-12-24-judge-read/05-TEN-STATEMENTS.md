# Is each statement what the page says?

Read by me from the page to the definitions, in the tree of patch 21. SOURCE for the text, INFERENCE for the judgement. The page is `E4-shelf/README.md` unless named.

**Verdict: all ten say what the page says.** Two are worth a word more on the page (1, 7).

| | Page | Statement | Same? |
|---|---|---|---|
| 1 | **08**: a run that returns `prime.0(⟨⟩)` had an input ⟨n, `claim.0(c)`⟩ and n is prime; every input, allowance, schedule | `ShelfPrime.primeRun` | Yes. `PrimeNat n` is `2 ≤ n ∧ ∀ d, d ∣ n → d = 1 ∨ d = n`. σ, v, k, o are all free. It says nothing of c, and the page doesn't either |
| 2 | **08**: exactly the right certificates can get this yes | `ShelfPrime.yes_iff_good` | Yes: *some* schedule and allowance on the left; `Good` is Lucas' test with rising prime factors whose powers multiply to n − 1, each with its own certificate |
| 3 | **08**: with the formula's allowance there is one run, not cut off, it returns, pays no more, and says yes exactly for a right certificate | `Cost.enough` | Yes. Its condition `x.ok program` is "the edition lets the input in" by `enters_prime`. "Isn't cut off" follows from "returned" |
| 4 | **10**: a yes means a0² < d < (a0+1)², the right first period, x² = dy² + 1, and least | `ShelfPell.smallestRun` | Yes. Order of the input ⟨d, x, y, 0, a0, rows⟩ as on the page. "First" is there: every row but the last has a second number above 1, the last is (a0, 1, 2·a0). x and y are positive. Least in both numbers at once |
| 5 | **10**: the least solution with the right period is accepted, without a schedule, at some price | `ShelfPell.acceptsLeast` | Yes. `Returns` has "no schedule" in it and speaks of every allowance: enough gives the yes, too little gives a refusal |
| 6 | **13**: a yes means rows of n bits, some two different words differ in exactly d places, any two in at least d | `ShelfCode.distanceRun` | Yes. A word is a sum of chosen rows modulo 2, for any choice; `distance` counts places that differ. A code with one word only can't get the yes, since two different words must exist |
| 7 | **08, 10, 13**: an input gets the yes on edition 3 exactly if on edition 4 | `BothEditions`, `PellBoth`, `CodeBoth` `.same_yes` | Yes. It speaks of `lift v` for v of edition 3; that this reaches every value of edition 4 is `lift_lower` |
| 8 | **16**: a run that returns 1 had an input ⟨n, k, e, a⟩ with `Good`, and n is prime | `ProthShelf.prothRun` | Yes, with the same `PrimeNat` |
| 9 | `E4/THEOREMS.md` 1: every run ends, in one way only | `LoomE4.run_exactly_one` | Yes: one outcome for each program, schedule, input, allowance, admitted or not; "getting stuck counts too" is said |
| 10 | `E4/THEOREMS.md` 6: the division is right | `LoomE4.divmod_right` | Yes: value, x = yq + r, r < y and no other pair, and the case y = 0 |

**Down to the definitions.** `Runs` is: from the start state, by single steps, to a stop. I read `plan`, `pay`, `step`, `Reach`, `Ends`, `start` and `Returns`, `Behaves`, `Price`, `total` once whole (`E3/LoomE3/Run.lean`, `Refused.lean`, `Rules.lean`, `Allowance.lean`; edition 4 borrows them word for word).
Work is looked at before construction, nothing is paid by a refused event, a schedule stops one visit of one site. No assumption hides in them: `Runs` has no condition that the program or input is admitted, so the statements on "every input" mean it.
**Not read here**: the price table line by line, the readers that turn `data/*.json` into programs (`same4` in the audit compares the printed programs; it runs beside the proof files' code, as the first report says), and the statement's agreement with the pages of the editions.

**Can the assumptions be met?** Yes for all: `returns7`, `price2`, `sample_yes` are runs that give the yes, with their prices.

**The two public lines that were there before the series.** On the front page: "for two example programs … whenever a run on an input of the documented form ends in yes, the claim is true": right, and today less than what is proved.
`examples/README.md` still says of the checkers "All three have been tested, none is proved": too modest since these proofs; patch `b` of the owner's mends it.
