# What "this program behaves so on every input" must say

Written before the patches, the proofs or any review of them was opened. Read for it: `reference/lean/E3` and the edition page at commit dcb7e1195994d6e46c964d49a40f652890a6df68, nothing else. SOURCE marks what stands there; the requirements themselves are PROPOSED.

## Words

SOURCE. `outcome P σ x k` is the one outcome of the run of program P under schedule σ on input x with allowance k; `Runs P σ x k o` says o is it. An outcome has an end, a balance left and the list of paid events. The end is one of five: returned, failed (a call that no rule matches), cut (allowance short), interrupted, malformed. `Price P σ x p`: some allowance lets the run finish (return or fail), and its events cost p.

## A reader who hears "on every input in D, P gives f(x) at the price p(x)" takes it to mean

1. **For all inputs, then for all allowances.** ∀ x in D, ∀ k. The order is no matter between two "for all", but no "there is" may slip in: "some allowance is enough" is weaker than "each allowance that covers p(x)", and "for each k there is a price" is weaker than one price per input that doesn't depend on k. So p and f must be functions of the input, fixed before the allowance.
2. **The end is named.** With k ≥ p(x) in both numbers the end is `returned (f x)`, this constructor and this value. "Finishes" isn't enough, since failing at an unmatched call also finishes. If a program is meant to fail on some inputs, the statement must say which end and with which report.
3. **The run happens.** Runs exist and are unique for every k (`run_exactly_one`), so "every outcome o of the run satisfies ..." isn't empty here. But this is a theorem about the definitions, not part of the words. A definition that says "∀ o, Runs ... → ..." relies on it; one that uses `outcome`, or says "there is an outcome", doesn't.
4. **The price is exact and total.** The sum of the paid events is p(x), equal in both numbers, not merely at most; and it is the whole sum, the event of entry (1,0) included. What is left is k − p(x).
5. **Too little allowance.** If k misses p(x) in work or in construction, the run is cut. It doesn't return something else, doesn't fail, doesn't get stuck. A reader takes this from "the price": less isn't enough. It follows from 2 and 4 by `finishes_iff_covers`, for finishing; that the end is then `cut` and not `malformed` needs admission, and that it isn't `interrupted` needs the empty schedule. Better to say it in the definition, or to prove it once from the definition.
6. **The program and the input are ones that the edition lets in.** `Program.admitted P` and `Value.ok P x` for x in D. Without this the theorem can be about a program that the edition refuses, so that no run exists. `admitted` isn't all: the edition also refuses, before any event, an analysis as operand of a primitive (`screened`); `Program.enters` joins admission, input, screen and schedule. The definition should ask `enters P none x`, or the text must say that the screen isn't covered. Distinct sites are assumed by `admitted` and not checked: this doesn't touch value or price without interruption, but must be said or proved by comparison with a document.
7. **No interruption, and said so.** σ = none. The statement is then about runs that the host leaves alone. A stronger one for every schedule can only say: either interrupted, or the same. A reader must be told.
8. **Inputs outside D.** Either D is every admitted input, or the statement says that it is silent about the others, or it gives the end there also. D must be a visible part of the statement, and the reader must be able to see what a natural number, list and so on looks like as a value. An input outside D may return some wrong thing, fail, or cost more, and the theorem is true still.
9. **D isn't empty.** If D is a predicate on values, "for all x in D" is true of every program if D holds of nothing. So D's non-emptiness belongs into the definition, or a witness beside each use. If the inputs come from a Lean type through a coding (`∀ a : A, ... enc a`), then A must be inhabited, and `enc` must be the coding that the reader thinks of: a constant `enc` makes "every input" one input.
10. **The specification is independent of the program.** f and p must be given in terms that a reader can check without the program. If f is defined as "what the run returns", the statement is true of every program that finishes. No definition can prevent this; it has to be looked at in each use. For p, a recursion that mirrors the run is a true but less telling price; a closed form or a bound that is proved beside it says more.
11. **Finiteness of the claim.** It speaks of all natural numbers, with no limit of machine, storage or depth. A compiled program or the reference evaluator may stop for such reasons (CHOICE 4). And values here are contents: names, evidence lines and the record are not in the claim.
12. **Uniqueness.** Two behaviours of the same program on the same D have the same f and p on D. This is a good test of a definition: if a program could satisfy it with two different results or prices for one input, the definition is too weak. Provable from `runs_unique` and `price_unique`, if 2 and 4 are said well.
13. **It must be refutable.** For each clause there is a small program which breaks only this clause, and for which the negation can be proved: wrong value, right value at a wrong price, failure on one input, refused program, refused input.

## The smallest text that says it

For P, a set D of values, f from values to ends or values, p from values to pairs, over the names of `LoomE3`:

    D has a member, and for every x in D:
      P.enters none x = true, and for every allowance k, with o = outcome P none x k:
        if p x ≤ k   then o.result = returned (f x), total o.trace = p x (so o.bal = k − p x)
        if not       then o.result = cut r for some r

Allowed changes: a type of inputs with a coding in place of D; ends in place of values. The second line may be a theorem from the first, but then the theorem has to be there.

## What I shall look for as faults

"≤ price" for "= price"; the order of k and p turned round; ∃ k for ∀ k; only one of the two numbers compared; `finished` for `returned`; admission missing or only for the program; silent screen; D empty; f or p allowed to depend on k; σ quantified in the hypothesis so that it can't be met; the price without entry; a theorem whose name says more than its statement.
