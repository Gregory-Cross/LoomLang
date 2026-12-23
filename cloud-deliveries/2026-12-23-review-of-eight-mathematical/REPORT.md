# Review of eight results: 0367, 0368, 0369, 0371, 0372, 0375, 0376, 0384

Written 2026-12-23T13:23:30Z, after everything else was pushed.

## Verdicts

| Result | Verdict | Rely on it for | Correction before use |
|---|---|---|---|
| 0367 Holes in a surface | **PASS WITH NITS** | `homology.0(…)` gives the integral homology of the complex in the input, torsion included | 33 new wrong inputs for the tests; the page may now say that the projective plane and the Klein bottle ran to the end |
| 0368 Identities that prove themselves | **PASS WITH NITS** | the eight identities for all n: the paper proof is right, and a run checks its polynomial equation | say what a 1 does *not* show (patch) |
| 0369 The drawing with its prices | **RETURN** | nothing yet; the numbers it does draw are right | it refuses true records and hides stops in long runs (patch) |
| 0371 A gallery of checkers | **PASS WITH NITS** | `SHOWN` means that the program accepted exactly this question | visitors can't use it before the patches: with their own build every answer is `UNKNOWN` |
| 0372 Who wins, with evidence | **PASS WITH NITS** | the value of the graph in the input, a draw by endless play included | one page patch; tests for 11 guards |
| 0375 Ten exercises | **PASS WITH NITS** | every answer and every price | publish only the corrected pages: two checks pass a wrong program |
| 0376 Always positive | **PASS WITH NITS** | positive, never negative, or negative somewhere, for a symmetric matrix of whole numbers | one false heading (patch); tests for 22 guards |
| 0384 Same answer, lower price | **RETURN** | the *answers* of all thirty changes, under their conditions | four savings are wrong as stated, and the tool suggests some changes that are refused (patches) |

In none of the four checkers, and in none of the gallery's programs, was a false claim accepted.

**Show a stranger first: 0372 and 0376** (PROPOSED).
- **0372**: everybody knows tic-tac-toe. Loom accepts the evidence that perfect play is a draw: 5,478 positions, 11,644,290 work. Let visitors run the draw on two positions (2,654 work), not the full board, which writes 6.5 GB of record. Say that Loom checks the graph, not that the graph is tic-tac-toe.
- **0376**: it begins with x² + y² ≥ 2xy. Its trap is good: (7x − y)² − x² is positive at every point from −5 to 5 and negative at (1,7).

## Still open

1. **Nobody but its author has reviewed any patch.** I looked at the drawings and had a third newcomer try the corrected exercises.
2. **Applying a patch needs a new OUTPUT_BINDINGS.json** in the author's folder.
3. **Decision on 0384**: should it go to writers as a page? PROPOSED: yes, with `patches/catalogue.patch` applied, and with the sentence "saving work can cost construction" (rows 8 and 18).
4. **Decision on 0371**: which build may the gallery trust? It is bound to one binary. The patch describes how to bind another.
5. No person has tried any of the pages. All readers were AI sessions.

## The faults behind the two RETURNs

**0384.** SOURCE, reference evaluator; prices are work/construction.
- Row 30, a loop that carries a fixed value. The formula counts one jump too few for the usual loop, whose last turn only returns. One turn: 118/8 becomes 120/8, so 2 work is lost; the row says 1. With two turns and a value that costs 4 work nothing is saved; the row promises 1. Right: (n − 1)·q(e) − (n + J + x), where J is the number of jumps and x the number of arguments that must be bound first.
- Row 23, three equal comparisons. The word "natural" is missing. For compare(x, 0) with x = ⟨⟩ the saving is 7/0, not 49/4.
- Rows 7 and 29. "Exactly once" must mean once in the run. f(p) = add(s, s), where s is one read of p, applied to add(0, 0): 54/2 becomes 77/3; the row promises to save 2.
- The tool suggests rule 1 for `add(let o = case_of … in o, 1)`. The result is refused before the run.
- What holds: 26 rows as written; no answer changed in 36,000 drawn cases. Row 24 is never a saving, and 8, 9, 10, 18 and 19 save only under an inequality. If a change is dearer on neither axis, the new program returns under every grant under which the old one did. That is a theorem. [All thirty rows](0384/TABLE.md)

**0369.** SOURCE.
- A stop for work in an addition or subtraction is often refused as damaged: 336 of 512 true records. Smallest: the example of the newcomer page "Read a record", first.json with W = 35. All 224 runs interrupted before a quote are refused as well.
- In runs over 40 lines the step that couldn't be paid can be missing: 42 of 57 stops.
- "Record consistency checked" stands also under a record whose result was changed from 7 to 8.
- It shows no wrong number: 3,965 pictures of true records. After the patch it is worth showing, on the page "Read a record": first the run of first.json, then the same run with W = 35. The mode for planned names should stay off visitors' pages.

## The four checkers

| | False claims tried | Lost guards that matter and that the author's tests miss | Price |
|---|---|---|---|
| 0367 | all complexes with up to 4 points against 45,360 claims; about 173,000 wrong certificates | 70 of 88 | all ten right; projective plane and Klein bottle completed for the first time |
| 0368 | 64,792 inputs | 83 of 124 | all 296 runs right, formulas exact |
| 0372 | all games with 1 and 2 positions; all 10,648 games with 3 (joined from row results); 150,000 drawn | 11 | right, also for the full board |
| 0376 | 351,339 inputs; all forms with n = 3 and entries from −2 to 2 have a certificate | 22 by all inputs, 6 more by the main panel alone | right, also E8 and A22 |

- A right certificate exists for every true claim in the boxes. Only 0368 has a stated limit of form: each graph accepts one certificate, up to padding.
- The price bounds of 0367, 0372 and 0376 are proved but useless as a grant (0372: 55 times too high for the full board, the others far more).
- What a yes does not cover: that the graph or matrix belongs to the game or inequality you had in mind (0372, 0376), and for 0368 the edges, the range and the first value, which rest on the paper.

**The common gap is in the tests.** The authors change a certificate in a few ways, and mostly a second fault refuses it too. These belong into the tests (PROPOSED):
- 0367: [WRONG-INPUTS.json](0367/WRONG-INPUTS.json), 33 inputs; first the segment cut in two, claimed as two pieces and a ring.
- 0368: [guard-tests.json](0368/guard-tests.json), one input for each of the 83 guards.
- 0372: the table in [its review](0372/REVIEW.md), 11 inputs; first one won end, claimed for the other player.
- 0376: [EXTRA-INPUTS.jsonl](0376/EXTRA-INPUTS.jsonl), 27 inputs; first the matrix [[0]] claimed as positive with T = [[0]].
- 0371: [own_tests.py](0371/scripts/own_tests.py), 140 checks. The author's tests notice 7 of 66 removed guards and end with exit code 0 even when a row fails.

## The gallery and the exercises

**0371.** The newcomer wrote 15 claims for four checkers: 8 shown, 7 not shown, all rightly, after one attempt lost to the binary's hash and one to a slip of their own. 668,814 false claims gave no `SHOWN`. The one way found to get "4 is prime" shown needs somebody to replace the evaluator's file while the tool waits for its lock. The patch checks the file again.

**0375.** Three newcomers did all ten, in order, without the answers and without a refused start. They stopped at words: "private-event line", "stop axis", "ample allowances", and at the missing example of a `let` before exercise 7. In exercise 7 a program that says yes whenever n ≤ 2q passes all three checks and also says yes to ⟨5,3⟩. The reader gave RETURN for that. I changed it to PASS WITH NITS, since no answer is false and the page says that a check is no proof. The [corrected pages](0375/pages/docs/start/EXERCISES.md) use the words of the newcomer pages and fit beside them.

## How it was checked

- One reader for each result, apart from the others; expectations written first (EXPECTATIONS.md here and in each folder). I had read the reports, not the proofs, before I wrote mine.
- [tools/e3.py](tools/README.md), an evaluator of my own, agrees with the reference evaluator on 10,000 random programs in ending, value, prices and number of steps.
- [lead-checks](lead-checks/README.md): I repeated the decisive findings. That includes a certificate for the full tic-tac-toe board, built anew, with the same price to the unit, and 15,000 drawn embeddings for the gallery's planarity checker, where its reader had tried few graphs.
- Planted faults were noticed in the tests of every folder. They are weak for primes and Pell in the gallery (1 of 90, 1 of 150).

| Folder | Patches (each applies to the author's branch) |
|---|---|
| [0367](0367/REVIEW.md) | wrong inputs; page |
| [0368](0368/REVIEW.md) | what a 1 shows |
| [0369](0369/REVIEW.md) | draw.py |
| [0371](0371/REVIEW.md) | gallery.py; pages |
| [0372](0372/REVIEW.md) | page |
| [0375](0375/REVIEW.md) | both pages with five new starts; links in the newcomer pages (applies after newcomers.patch) |
| [0376](0376/REVIEW.md) | inequalities and page |
| [0384](0384/REVIEW.md) | catalogue and borders; suggest.py |

## NOT RUN

The authors' own scripts, except the gallery, the drawing and the suggestion tool; the evaluator binary that the authors used; compiled programs; Windows; other browsers; the outside sources that the proofs cite; the loss of two guards at once; the 36 programs that 0384 leaves unbound; 0367 for all complexes from 6 points on. Some check scripts take longer than a minute, up to 40 minutes for all guards of the gallery.

Lessons: remove each guard once and see whether the tests notice; a panel of 240 wrong inputs looked thorough and missed most of the guards, because nearly every wrong input had a second fault (0367/REVIEW.md, 0376/REVIEW.md).
New ideas: a script that removes each guard of a checker in turn and asks for one input per guard, run before any certificate checker is sealed (for the workshop and the trusted checker); a reading mode of the reference evaluator that gives ending and price without the 6.5 GB record (for the evaluator); let suggest.py test its own suggestion for admission before it prints it (for 0384).
