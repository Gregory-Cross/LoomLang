# Two programs proved right for every input, and three checkers reviewed

Written 2026-12-23T10:02Z.

**Proved in Lean 4.34.0**, on the text of e907dbfa unchanged; no `sorry`, no added axiom, no `native_decide`:
- **The remainder by two.** All five frozen statements, word for word. A stronger one beside them: for every n and every grant there is exactly one outcome; if the grant covers the price F(n), it is n mod 2, exactly F(n) is paid and the rest is left; if not, the run is cut, for a kind that is really short.
- **Its price as a formula.** With m = ⌊n/2⌋, the construction is m·bits(m) + 3m + 3 − 2^bits(m) for n ≥ 2, and 2 for n = 0, 1. The work is an explicit sum of m terms, with a bound beside it.
- **The sum of a tuple of any length.** The same full statement, an exact price by a recursion along the tuple, and a bound that can be read: work of the order m·(log m + log S) for length m and sum S.
- Both programs also on every other input: they return none, at a stated price.
- **Seven wrong versions**, four of the first and three of the second. For each Lean proves that the statement is false for it.

**Verdicts**

| Checker | Verdict | Main point |
|---|---|---|
| 0348 shortest paths | PASS WITH NITS | the page doesn't give the format of a certificate, nor two conditions that the checker asks for |
| 0353 Pell's equation | PASS WITH NITS | the stated price ceiling is false for some refused inputs: it forgets the width of `mode` |
| 0354 integer matrices, both programs | PASS WITH NITS | the page doesn't give the format; the obstruction is a complete criterion, and the text claims less |

No wrong certificate was accepted and no right one in the stated format was refused. No program needs a change; all six patches change texts only.

**Show to strangers first: 0348**, with its patch. Its proof is complete on the page and needs only addition; one small graph shows why each part of the evidence is there. 0353 rests on a theorem that it cites; 0354 needs more algebra.

**Still open**
- That the Lean text says what the pages of edition 3 say is no theorem. That holds for everything here.
- The exact price of the tuple sum has no closed form here, only the recursion and the bound.
- Runs with a scheduled interruption: only the lemmas on cuts cover them.
- The three checkers aren't proved in Lean. The theorem that 0353 cites was not read: its site could not be reached.

## Part one
Files: `PAGE.md` (55 lines, for a mathematician), `STATEMENTS.md` (the frozen statements read critically, wrong versions, missing lemmas, what `Programs/` proves), `lean/Proved/*.lean`, `lean/check.py`, `lean/evaluate.py`, `lean/logs/`.

- **The frozen statements are right, but three things are not visible in them.** Existence of the run isn't in the statement; it follows from `run_exactly_one` and is not assumed. "Cut" doesn't say for want of what. Grants that aren't comparable with the price aren't covered. The stronger statement has all three.
- **The author's drafts.** `admitted`, `computes` and `correct` passed unchanged. Three small steps failed and are mended: `testPrice_C` and the two short grants. The obstacle was memory, not mathematics; the text builds here in half a minute.
- **General lemmas** for every program are in `lean/Proved/General.lean`; `STATEMENTS.md` says where each would go. `Examples.lean` uses them to give the three programs of the text the full statement in one line each.
- **Axioms.** `lean/logs/check.txt` prints them for each named theorem. None of the 97 theorems rests on more than `propext`, `Classical.choice` and `Quot.sound`.
- **Planted faults.** 18 of 18 noticed in the Lean files, and all 3 planted in the comparison.
- **Comparison.** 456 documents, on the reference evaluator and on `e3run`: every price and every end as proved. The evaluator was built on Linux with OCaml 4.14.1, so it isn't the recorded image. For one document of each program, the text's own reader gives exactly the program of the theorems.

## Part two
Each package had one reader, apart from the others, who wrote `EXPECTED.md` first. I read the three pages, proofs and program sources myself, checked the decisive findings, and checked that the patches apply.

| | 0348 | 0353 | 0354 |
|---|---|---|---|
| Small certificates, exhaustively | 745,982 | 86,472 | about 324,000 |
| Mutated certificates | 300,000 | among 125,661 in all | 74,000 |
| Answers compared with a program of our own | 7,500 graphs | 125,661 | 13,050 |
| Runs on the reference evaluator at the exact price | 255 | 150 | 316 |
| One unit less, work / construction, all cut | 64 / 64 | 51 / 51 | 52 / 52 |
| Dropped or changed tests noticed | 49 of 61 dropped, 33 of 33 swapped | 5 of 9 | 15 of 16 |

Every planted fault that went unnoticed drops a test that the other tests already imply; the reviews argue each. The authors' price tables agree with our own interpreters.

- **0353, smallest example for the ceiling that we have:** d = 2, claim (3,2), `mode` = 2^240000. It is rightly refused, at W = 480525; the stated ceiling is 457028. Accepted inputs are not affected. The packet's copy of the published table also lacks d = 34.
- **0353, PROPOSED:** two floor tests follow from the others. Without them d = 13 costs 19% less work. A changed program needs its own review.
- **0348:** the start documents carry the label `E3-old-wire-trial`, which `e3run` refuses; with `K0` and `H0` they run.

## NOT RUN
The authors' scripts; the linked-exact observer; compiled Loom programs; Windows; the largest cases of the price ladders on the reference evaluator (computed with our own interpreters only); the 0354 frontier start (it did not end in 100 seconds); the fourth wrong version of parity as a fault planted in the proof (it is refuted by a theorem instead).

Lessons: state a result about runs for every grant, with existence inside the statement; then "enough", "one unit less" and "incomparable" are one theorem, and one lemma gives it for every program.
New ideas: put `General.lean` into the text (applies to every later program proof); drop each test of a checker in turn by a script, since every unnoticed drop is a gap in the tests or a lemma for a Lean proof (applies to all certificate checkers); prove 0348 in Lean next, because its proof uses only sums along a walk; ask every checker page for a box with the input format.
