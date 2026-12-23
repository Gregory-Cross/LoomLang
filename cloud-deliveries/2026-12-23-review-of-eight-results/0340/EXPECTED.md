# 0340 expected, before opening the delivery

Clock: 2026-12-23T09:08:37Z. Read so far: the review card, the list of file names, Edition 3's page, PROGRAM-INPUT.md. Never edited afterwards.

## What a complete statement must say

1. **The objects.** Degree n; points 0..n-1 or 1..n (said once and kept); a permutation in one-line form as a tuple of n naturals; a list of cycles as a tuple of tuples. What a cycle (c0 c1 ... ck-1) means: c_i goes to c_(i+1), the last to c0. If the cycles are not disjoint, either refused or the order of composition said.
2. **The question.** Either "is this list of cycles the cycle form of this permutation" (checker), or "compute the permutation" (constructor), or both. The names CHECKER and CONSTRUCTOR suggest both.
3. **Boundary cases, each with its answer:**
   - n = 0: empty tuple, empty cycle list, accepted; the program must not read field 0 of it.
   - n = 1: with () or ((0)).
   - fixed points: must they be written as 1-cycles, may they, or must they not?
   - a repeated point inside a cycle, or in two cycles: refused.
   - a point >= n: refused; huge naturals too.
   - an empty cycle ( () in the list): refused or ignored, said.
   - noncanonical order (cycle rotated, cycles permuted): accepted as the same permutation, or refused by a canonical rule, said.
   - claimed length (if the certificate writes n or the lengths): checked against the real one.
   - padding: extra fields of the outer tuple, more fields in the image tuple than n: refused.
   - wrong kinds: a natural where a tuple is expected, a tuple where a point is expected, a case value: refused, not a crash, or excluded by a precondition.
4. **Quantifiers.** "For every input value that Loom can hold" or "for every tuple of the shape ...". The second is weaker and must be said.
5. **Both directions.** Sound: accepted implies correct. Complete: every correct one is accepted (or every canonical one).
6. **The resource clause.** An answer needs grants at least the price; a smaller one stops the run with no answer. Price as an exact formula in n, number of cycles and the bit widths, with what it depends on.

## The proof

Likely gap places: distinctness across cycles (a counting argument needs range + distinct + count n; two of the three don't give a permutation); surjectivity from injectivity on a finite set; termination of the recursion; the out-of-range `get` that gives none, and what comparison with none returns (none, not order.1), so a missing `else` arm; that an analysis whose subject is not of the choice gives none and skips else; the invariant for a loop with an accumulator tuple; the proof speaks of the abstract algorithm, not of the sites in CHECKER.json.

## What I expect to find

- Right: core relation on well-shaped inputs, prices of the panel.
- Possibly wrong: malformed shapes accepted (padding), or a structural none / unmatched call as the answer instead of a "no"; wording of the frontier ("largest" when only largest tried or only for one family of inputs); price formula valid only for one shape.
- A tuple in Loom can't be updated in one step, so building a tuple of n fields needs either a fixed-size program per n or a chain of nested tuples; I expect a fixed maximum degree, or lookup by scanning. So the program may be for ONE degree or be generic with nested tuples; the page must say which.
- Missing: literature or novelty remarks, comparison with the straightforward checker, statement for malformed input.

## My checks

A. Read both programs site by site against the statement.
B. A program of my own from the statement alone; compare at least 100 evaluator answers, by kind; all tuples exhaustively at small degree; mutations; malformed values.
C. Price by hand from E3-b, against measured debits; grant = price, W-1, C-1.
D. Frontier: both sides.
E. One planted fault in each program, seen by B.
