# Two certificates, read

| | Verdict |
|---|---|
| **A**, a refutation checked (0660) | **MEND, done.** Worth a place, as program 23, in a shorter form with a stronger theorem |
| **B**, never negative by squares (0662) | **MEND, done.** Worth a place, as program 24, in another form with a stronger theorem |

**Neither author's program is wrong.** No false yes in my wrong evidence or in 2,900 damaged inputs of every kind, and their proofs compile again and are about the files that run. Two things kept them off the shelf:

1. Their theorems speak only of inputs of the right form, though the programs check the form themselves. On the shelf a yes holds for every input.
2. Their records are too long. The shelf stops at 64 MiB: the author's A needs 81 MB for "six people" with my short proof, the author's B 122 MB for Motzkin's polynomial and 95 MB for Cauchy with three pairs.

The new forms need about a third of the record for A, and for B between a third and a sixteenth in most questions. In B this often costs more work with four or more variables or a high degree.

## Still open

1. **Two questions for the owner.** May program 23 go on the shelf: it checks a proof that some conditions can't all be met? May program 24: it checks that a polynomial is never negative, because it is a sum of squares? My lean: yes to both; if only one, 24.
2. The patches need letters of the list: 1 needs p and s; 2 and 3 need b, c, f, k and l. With a no to one of these they have to be fitted.
3. **I wrote the two programs, their proofs and pages, so somebody else has to read them.** Lean has checked the proofs. The mended pages had no second reader.
4. There is no proved allowance for either, as program 21 has one.
5. No file from a real SAT solver was tried, only files in that form written here.

## What may be said in public

- If a run of program 23 answers `1`, no choice of true and false satisfies the conditions; if one of 24 does, the polynomial is never negative, for all real numbers. Proved in Lean, for every input and allowance, by edition 4's rules as written down there. Not proved: that the evaluator follows them, or that `run.py` copies the question rightly (tested).
- *Not:* that a no says anything about the claim, that every polynomial that is never negative has such squares, that 23 replaces a solver or takes every solver's proof, that the conditions describe the puzzle.

## The patches

`series/`, after the list, each tried on a new clone: `1-proofs-23-24`, `2-program-23` with a script for DIMACS, LRAT and DRUP files, `3-program-24`, and `3-program-24.without-23`. How: [INSTALL.md](INSTALL.md).

| Run, on Linux | Result |
|---|---|
| proofs of `E4-shelf` from nothing | 172 files passed, 120 theorems, only Lean's three axioms |
| planted faults | 5 of 5 for 23, 4 of 4 for 24; five more in the programs, all noticed by my tests |
| the shelf | 58 `MATCH`; without 23, 55 |
| pages | 582 as printed, 0 not |
| thirty questions each | 60 of 60 yes; wrong evidence, 11 pieces each: no yes |
| solver files | 900 random formulas, no yes for one with a solution |
| compiled with gcc 13 | 11 starts, same record byte for byte |

After these runs only the allowance that the solver script writes was lowered. What it touches was run again: its random test and the pages 21, 23 and 24; the proof folder is the same byte for byte.

**How many programs?** Twenty-four are the most I would put there; the next certificate should replace one. **To show first: 24.** Its question needs no new word and its evidence can be checked by hand.

**NOT RUN:** Windows and macOS, the two in the browser, other compilers than gcc 13, `check_pins.py`, the other planted faults of the folder, a person as visitor.

More: [what I expected](01-before.md), [the mathematics](02-mathematics.md), [what I found](03-reading.md).

Lessons: a program that checks its input's form deserves a theorem that says so, and damaged inputs of every kind find what thirty good questions don't: my own first draft of 24 said yes to a size that was no number.
New ideas: PROPOSED (1) one evaluation at a power of two can replace a comparison coefficient by coefficient wherever polynomials are checked, for example in program 12 (shelf, `agree` in Shelf4/Squares/Meaning.lean) · (2) `Shelf4/Back.lean` goes from a yes back to an input of any kind and could shorten later proofs (reference/lean) · (3) a check that runs every whole JSON file printed on a page (docs/start/check_pages.py; mine is checks/page_examples.py) · (4) a patch for a page that names its place by a mark in the text, so that a no to one letter needn't mean fitting (all lists)
