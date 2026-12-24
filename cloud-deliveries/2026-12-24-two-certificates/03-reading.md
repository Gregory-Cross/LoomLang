# What I found

SOURCE: runs of mine on Linux with the evaluator built from the base, unless marked. "Here" is my shorter program, "author" that of the branch. Tables in `results/`.

## 1. The theorems (card's question 3)

| | Author's A | Author's B | 23 and 24 here |
|---|---|---|---|
| About the program that runs? | yes: the graph in Lean and the file agree when compared whole; I repeated it | yes, repeated too | yes; the folder's own check compares them |
| For which inputs? | n and m numbers, clauses and hints lists of lists of numbers | the right form, all exponent lists of one length, no double rows or keys: **given, not concluded** | **every value** |
| What it says | no solution | ≥ 0 at every tuple of fractions | A the same; B equal to the sum in every commutative ring, ≥ 0 in every ordered one, the real numbers included |
| Does right evidence get its yes? | tested | tested | proved |
| Every allowance and interruption? | without interruption only | all | all |
| Axioms | Lean's three | Lean's three | Lean's three |

All author's files compile again: 8 for A, 15 for B.

**Does the program say yes to an input that isn't typed?** The authors' two: no, in 1,600 and 1,300 damaged inputs of all kinds, and by reading (INFERENCE): the programs check every shape themselves. Their theorems just don't say so. **My first draft of 24 did:** with no variable in the polynomial the size h wasn't looked at and could be a tuple. The claim was true all the same. Mended by one comparison; since then none, and the theorem covers it.

## 2. Thirty questions, and wrong evidence (question 4)

Thirty questions each, evidence made by my own search or by hand, judged by a second program in Python that shares no code with the checkers.

- **A:** 30 yes from both. **B:** 30 yes here, 29 from the author: a square with weight 0 is refused there. Harmless either way.
- **Wrong evidence,** 11 pieces each: no yes from any of the four. A negative weight, sum right and claim false (−x² = −1·x²): `2` here; the author's program, given a pair in place of the weight, answers `option.0(⟨⟩)`, so not a yes.
- **The tests can fail:** five faults planted in the programs, each gets a false yes and is noticed (`results/plant.txt`).

## 3. A and the files of solvers (question 5)

`from_solver.py` on the shelf reads DIMACS with LRAT, DRUP or DRAT as text. What it has to do:

| | In the file | Here |
|---|---|---|
| clauses | 1 −3 0 | the same list; `run.py` makes two numbers of it |
| numbers of clauses | from 1, with gaps (LRAT) | from 0, without |
| hints | LRAT has them, the last one is the contradiction | the same order. For DRUP they are looked for, and unused steps left out |
| deleted clauses | `d` lines | left out |
| RAT steps | allowed | **refused** |

**Does the meaning stay?** Yes. The clauses are copied one by one, so a yes speaks of the same formula. Leaving out deletions is safe: a step that follows by unit propagation still does with more clauses at hand. For RAT it would not be safe, since such a step needs that no other clause has a certain literal; and it isn't a consequence. A converter that numbers wrongly can only lose a yes, not win one.

Tried: `eight.cnf` (written by me in that form) as LRAT and DRUP; a RAT-like step, refused; 900 random formulas with gaps, deletions and damaged steps: no yes for one with a solution, and the program always agreed with the judge. A file from a real solver: **NOT RUN**, none was at hand.

## 4. Prices and sizes (question 6)

The shelf's script stops at a record of 64 MiB.

| | here: work, record | author: work, record |
|---|---|---|
| A, Nevada in 3 colours | 63,368, 19 MB | 198,365, 51 MB |
| A, six people | 63,984, 22 MB | 248,758, **81 MB**, too large |
| B, a² + b² + c² ≥ ab + bc + ca | 34,260, 6 MB | 72,770, 53 MB |
| B, Motzkin's times 4(x²+y²+1) | 252,817, 8 MB | 170,172, **122 MB**, too large |
| B, Cauchy for three pairs (6 variables) | 4,725,965, 11 MB | 137,866, **95 MB**, too large |
| B, mean of squares, 5 numbers | 2,118,013, 23 MB | 529,749, **377 MB**, too large |

(In the shelf's own inputs the prices differ by a few units: the check of h came later.)

**Where the time goes.** A, author: every literal of every hinted clause is looked up in turn. Here a clause is two numbers and a hint costs about 65 lines, however long the clauses are. B, author: for each key the whole list of products is gone through again. Here one evaluation at a power of two; no keys. **The price for that:** the numbers get s·(2h − 1)ⁿ digits. With many variables the work is far higher, as the table shows. With eight or more in degree 2 the author's way may be the better one; I didn't measure that.

**In a minute** (PROPOSED for compiled A, reckoned from one run of 2.1 s):

| | evaluator | compiled with gcc 13 |
|---|---|---|
| A, numbers of clauses over all steps | 8,000 to 12,000 | about 50,000 |
| B, mean of squares, degree 2 | 7 variables, 20 s; 8 didn't end in 100 s | 7 variables, 0.5 s; 8 not measured |

Eleven compiled runs gave the evaluator's record byte for byte: five larger ones and the six inputs of the shelf.

## 5. The two readers (question 7)

Two subagents with some algebra, nothing of Loom and only the page. Both wrote a question of their own that ran at the first try, and foresaw the answers of their wrong evidence: *can five people round a table alternate tea and coffee?* and *is (a⁴ + b⁴)/2 ≥ ((a + b)/2)⁴?* What they found false or unclear, all mended:

- 23: "only conditions before the step may be named" is false for numbers after the contradiction: they aren't looked at. A whole file for the small example was missing.
- 24: "multiply everything by a common denominator" is wrong inside a square, where a factor counts twice. There is now an example with a fraction. "How it multiplies out" contradicted another sentence and didn't say that each variable gets its own power.

They are language models, not people. The mended pages were not read again by anyone but me.

**The example that somebody would really ask:** for 23, whether three colours do for Nevada and its neighbours, the case that program 21 has to leave open. For 24, a² + b² + c² ≥ ab + bc + ca, and after it Motzkin's polynomial, where squares alone don't do.

## 6. The shelf (question 8)

INFERENCE. Twenty-four programs are the most I would put there. The table by interest carries it, since nobody reads the list from 1 to 24, but its row "a claim checked" now has eleven entries and is the one where a visitor gets lost. The next certificate should replace one, not join.

**Of all that waits I would show 24 first:** its question needs no new word, a reader can check the evidence by hand, and the page has a surprise. PROPOSED: "Begin with three" could name 01, 19 and 24 in place of 08. Not in a patch, because it changes the front of the shelf.
