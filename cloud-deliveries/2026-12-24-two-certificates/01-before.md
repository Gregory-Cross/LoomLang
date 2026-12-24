# Before opening the two programs

Written 2026-12-24T23:07Z, before any file of dot/0660 or dot/0662 was opened. Known so far: only what the card says of them. Everything here is PROPOSED.

Words: a *literal* is a variable or its negation; a *clause* is a finite set of literals, read as "or"; a *formula* is a finite list of clauses, read as "and". *Resolution* takes C with x and D with not x and gives (C minus x) union (D minus not x). A *weight* is the rational factor in front of a square.

## A. A formula without a solution

**The question.** "Here is a formula and a list of steps. Does the list show that no choice of true and false makes every clause true?"

**The form I would choose.** Clauses as lists of nonzero integers, 3 for the third variable, -3 for its negation (the DIMACS habit). A step is a new clause and the numbers of the earlier clauses that give it. The first choice to make is what "gives" means:

1. one resolution on a named variable: simplest to state, longest files;
2. unit propagation along the named clauses (reverse unit propagation with hints, as in LRAT): what solvers write;
3. unit propagation without hints (DRUP): shortest files, dearest check.

I would take 2, since 1 is nearly a special case of it, and 3 needs a search at every step.

**No must say where.** The number of the first step that does not follow, or "the empty clause is never reached".

**What a yes must not be taken for**

- That the formula is the one the asker had in mind. The coding of a puzzle into clauses is outside.
- That a yes for a *part* is a yes for the whole: that direction is in fact sound (fewer clauses unsatisfiable, then all are), the other is not.
- That a bad list means a solvable formula. No is about the list only.
- That a step may lean on itself or on a later one. This must be refused; it is the fault I would plant first.
- That "every step follows" is enough: the list must also contain the empty clause.

**Edges I will try.** The formula with an empty clause in it already (true yes with no steps); the empty formula (has a solution, no list can do); the literal 0 (its own negation: if let through, [0] may become false or cancel with itself); the same literal twice; a clause with x and not x; step numbers 0, negative, too large, equal to its own; broken shapes; a number such as 1.0 or a string for a literal.

## B. A polynomial that is never negative

**The question.** "Is this polynomial the sum of these squares, each with a weight that is not negative? Then it is never negative."

**The form I would choose.** A polynomial as a list of terms, each with a rational coefficient and a list of exponents, in any order and with repeats allowed; the evidence as a list of pairs (weight, polynomial). Weights are needed: over the rationals 2x^2 is a sum of two squares, but 3x^2 needs three and 7x^2 four; with weights each is one term. The program multiplies out and compares coefficients exactly, never in floating point and never at sample points.

**No must say where.** The first monomial whose two coefficients differ, with both, or the number of the first negative weight.

**What a yes must not be taken for**

- That it is ever zero, or positive: "never negative" is >= 0, and x^2 has a zero.
- That a no means negative somewhere. The list may be wrong. Worse, Motzkin's x^4y^2 + x^2y^4 - 3x^2y^2 + 1 is never negative and no list of squares of polynomials exists for it at all.
- That the real numbers may be replaced by the complex ones; there x^2 = -1.
- That the least value was found. For "p >= c" one asks about p - c.
- That decimals printed by a solver are exact. A rounded list gives a no, rightly.

**Edges I will try.** Negative weight whose sum still agrees (x^2 = 2x^2 - x^2, true claim, bad evidence; and -x^2 = -1 * x^2, false claim); weight 0; no squares and the polynomial 0 (true); no squares and another polynomial; repeated terms that cancel; exponent lists of unequal length ([1] and [1,0] are one monomial or an error, never silently two); negative exponents (1/x is not a polynomial; squares of it are still not negative where defined); denominator 0 or negative; broken shapes.

## The measure for both

A yes on an input that is not of the sort is the worst outcome, since the reader sees only the yes. For each: does the theorem speak of the program that is run, on every input or on typed ones; and if on typed ones, who checks that the input is one?
