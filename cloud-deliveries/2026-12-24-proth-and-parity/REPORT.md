# Two programs for the shelf of edition 4: Proth's certificate and binary equations, read

## Verdicts

- **A, the shorter prime certificate (0595): PASS, with mends. On the shelf as 16-proth-prime.** A yes (the answer 1) means that n is prime, for every input, allowance and schedule; exactly the right certificates get it; and the price of every value is a formula, exact, proved. My own mathematics agrees with theirs and finds more room: the proof needs neither k odd nor 0 < a < n, and k ≤ 2^e + 1 is enough, not only k < 2^e; the Lean proof now says so. On the same prime of 100 digits it costs a quarter of program 08 on edition 4 (73,074,319 against 289,963,966 work), and the 200-digit prime completes in 53 s here: it lacked only time.
- **B, binary equations (0596): PASS, with mends. On the shelf as 17-binary-equations.** `linear.0(⟨⟩)` means that w solves every row, `linear.1(⟨⟩)` that no x solves them all, each proved by itself for every input, allowance and schedule; neither the theorem nor the audit lets them be run together. Only one direction is proved: that a right w gets its yes rests on tests. The hand allowance is right but 43,000 times the need at 512 unknowns; a formula of the same simplicity, `W = 10k, C = 4k, k = (m+1)(b+2)(n+40)`, held on every input tried. It isn't cheaper than a good program for edition 3 (good-for's numbers), and its page claims nothing of the kind.
- **The authors' own checks saw 3 of my 10 planted changes** (A 3 of 5, B 0 of 5); the folder's check sees 27 of 27 now ([STATEMENTS.md](STATEMENTS.md)).
- **Program 13's cheaper count of ones: no change on edition 4 now** ([READING.md](READING.md#program-13s-cheaper-count-of-ones-question-8)): no gain at the shelf's sizes, and the proved program 13 on edition 4 would have to be proved again.

## Still open

1. **Owner:** good-for proposes programs 16 and 17 under the same numbers; whichever goes in second is renumbered ([INSTALL.md](INSTALL.md)). Both series wait for edition 4's freeze, like the folder they rest on.
2. **B, not proved:** that every right w gets its yes; that every system without a solution has rows that add up to 0 = 1 (true by elimination; `find.py` finds them); the allowance (a proof in Lean: about A's size, 400 to 600 lines, [ALLOWANCE.md](ALLOWANCE.md)).
3. **A, PROPOSED and not done:** a program that takes k ≤ 2^e + 1 and any k would show 7 and 73 too; it costs a new gate and its price proof. My lean: not now.
4. Fitting the three proof patches onto proofs-joined's `e4/` instead of `b/`: NOT RUN.
5. The pages after my last mends: no fresh reader yet.
6. NOT RUN: Windows; the compiler; program 08 at 200 digits; `docs/start/check_pages.py`; the 0596 and 0595 measurement harnesses (I ran my own).

## What I did

| Step | Where | In short |
|---|---|---|
| 1 | [BEFORE.md](BEFORE.md), [COMPARED.md](COMPARED.md) | written and pushed before any report; the authors' statements are those I'd ask for, but B's lacks its converse and neither proves completeness |
| 2 | [STATEMENTS.md](STATEMENTS.md) | ten planted changes that build; 3 seen as delivered, 10 now |
| 3 | [results/fresh.txt](results/fresh.txt) | from nothing on one CPU (`taskset -c 0`, `LEAN_NUM_THREADS=1`): 5 min, no warning, no theorem beyond `propext`, `Classical.choice`, `Quot.sound`, `leanchecker` once over the 40 modules |
| 4 | [RUNS.md](RUNS.md) | A at 50, 100, 200 digits beside 08, B at 32, 128, 512 with both answers; W, C, record bytes and lines, seconds; fairness of each comparison |
| 5 | [ALLOWANCE.md](ALLOWANCE.md) | the hand argument holds; no valid input needs more (all 7,528 small ones, the widest up to 512); a tighter formula |
| 6 | [READING.md](READING.md) | `mul` removed from A; names; inputs a user gets wrong; pages read by a fresh subagent: everything answered right, about twenty sentences mended |
| 7 | [shelf/](shelf/), [proofs/](proofs/), [INSTALL.md](INSTALL.md) | two plus three patches, applied in a fresh clone, the shelf alone and the proofs with it ([results/rehearsal.txt](results/rehearsal.txt)) |

**What is left of the authors' text** (SOURCE, `wc`): of A's Lean 989 of 1,065 lines (93 %), of B's 478 of 557 (86 %). Of the 31,307 lines that the two branches added, the five patches carry about 7,600, and those count each program file twice (shelf and proof folder, the same bytes, which the check enforces): about a quarter. Out: logs, frozen hashes, measurement harnesses, a constructor printer, B's `GraphDump`, the pure fold theorem and four lemmas nothing used, duplicate lemmas, 36 warnings, `#print` lines that the audit makes itself.

## Lines that are mine and need another reader

- [proofs/01-proth.patch](proofs/01-proth.patch): `Math.lean`, the generalised `proth` (three changed lines and its doc line) and `period_le_nonzero` without its unused hypothesis; `Program.lean` regenerated without `mul`, and the definition numbers one lower in `Meaning`, `Cost`, `PowerCost`; `Proved.lean`'s call of `proth`; `Prim.lean`, two lemmas.
- [proofs/02-rows.patch](proofs/02-rows.patch): the renames, the removals, the warning mends (unused `simp` arguments removed by `tools/unsimp.py`, `ite` rewriting in `Fold.lean`, unused binders in `Frame.lean`).
- [proofs/03-audit.patch](proofs/03-audit.patch): the 45 lines of statements in `checks/Audit.lean`; in `checks/check.py` the ten faults, the change of several files in one fault, and `SAME`; the README's sections on 16 and 17.
- [shelf/](shelf/): both pages, both `find.py`, the lines in `examples/README.md`.
- `tools/measure.py` was written by a subagent and checked by me (starts byte for byte those of `run.py`, prices those of `answers.json`, a planted stop); the tighter allowance formula is mine and tested, not proved.

Lessons: a check that only builds sees no emptied statement: all five changes to B passed, two that put a weaker theorem under the old name (it builds without touching a proof) and three that weaken a definition; writing each statement out with its words unfolded, as A's statement file partly did, caught them all ([STATEMENTS.md](STATEMENTS.md)).
New ideas: PROPOSED (1) every proved shelf program gets the tie of `SAME`: the proof folder's program file and the shelf's are the same bytes, checked (E4-shelf `check.py`); (2) each certificate checker on the shelf gets a converse theorem, "a right certificate gets its yes", as A has and B lacks (proof folders); (3) `linux-quickstart.py run` takes its 60 s cap from an option, so that a user can run the 200-digit prime from the page (reference evaluator, Linux page).
