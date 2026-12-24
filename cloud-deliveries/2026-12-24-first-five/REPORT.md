# The first five programs with their proofs, read

- **Edition 3: GO, now.** Two patches: the proofs of 01 to 05, and a page that shows what a proved program is.
- **Edition 4: GO after its freeze.** Two patches, fitted on the result of one-shelf: the guard, and the five programs.
- **The delivery (0617): no theorem and no definition is wrong.** It covers every input, wrong kinds too, and every allowance. I rewrote it shorter and added what it didn't say.

Order, commands and trees: [INSTALL.md](INSTALL.md). SOURCE, run or read here on Linux, unless marked.

## Still open

1. **Another reader** for my own lines, listed below. Nobody but me has read them.
2. **Owner:** may the page [PROVED.md](e3/2-page.patch) go in, with one sentence on the page of program 01 that leads to it? My lean: yes. Without it, `e3/1` stands alone.
3. **For the team:** guard-and-writer's patch for edition 4 and one-shelf don't fit together in either order. `e4/1` is the fitted guard; it takes the place of `E4-guard`.
4. The prices of 03 and 04 are exact but recursive. There is no short formula that says how much is always enough.
5. TABLE.md of proofs-joined says of 01 to 05 "nothing in these folders". If it goes on the front page, that row must change. Edition 4's `THEOREMS.md` doesn't name the new theorems; I left it alone because of the freeze.
6. NOT RUN: Windows and macOS; `elan` (I used Lean's archive 4.34.0); the compiler; the planted faults of the folder `E3`, of which I changed only two pages.

## The seven questions

1. **What I wanted**, written before I opened the delivery: [01-WANTED.md](01-WANTED.md).
2. **Compared**: [02-COMPARED.md](02-COMPARED.md). Its `answer_run` promises less than a visitor would think: it is silent on runs that are refused. Its `whole` isn't. With too small an allowance a visitor gets no answer, no wrong number, and the name of the kind that ran short. New is that each program is let in with exactly the inputs whose cases are built in.
3. **One version is enough.** Edition 4 had a theorem that says so, but of a copy of edition 3's definitions. `Shelf4/Carry.lean` says it of the original, for every program, input, allowance and schedule. It isn't small, 323 lines, but every proof on edition 3 can now be carried over. 01 to 05 are, in 57 lines.
4. **Length**: programs and proofs were 297 lines, twice. Now 262, once.
5. **Faults**: for each program one that empties a definition and one that weakens the statement under its old name, all still building. All ten are noticed, by the fingerprints and also by the pins alone. Edition 4's check notices the same ten.
6. **The page**: two fresh subagents who know no Lean both said rightly what is proved, what isn't, and what an allowance of 1 too little does. I mended after each; nobody has read the last version. The page on proving keeps its own example, the square: adding 2 needs no induction, so it would teach nothing there. So each page has one example.
7. **Patches and checks**: below.

## Checks

| | Edition 3 | Edition 4 |
|---|---|---|
| from nothing, one thread | [passed](logs/fresh-e3.txt), 8 min | [passed](logs/fresh-e4.txt), 9 min |
| axioms | Lean's three, 3,326 theorems | Lean's three, 3,140 theorems |
| `leanchecker` | 69 files | 106 files |
| planted files | [84 of 84](logs/faults-e3.txt), one of them honest | [68 of 68](logs/faults-e4.txt), one of them honest |
| the ten new faults on 01 to 05 | among them | [10 of 10](logs/both-checks.txt) |
| Lean against [the evaluator](logs/evaluator.txt) | 111 inputs, 0 differ | 111 inputs, 0 differ |

- For each of the 111 inputs the evaluator gave Lean's answer at Lean's price, and stopped for the right kind with 1 less.
- Edition 4's faults ran before I took a needless check of axioms out of the audit (three theorems on 18, which their own file guards already). The check from nothing ran after it.
- `e4/1` alone passes too ([log](logs/guard-alone-e4.txt)). All 34 fingerprints of guard-and-writer came out the same.
- `docs/start/prove/check_page.py` passes. It now covers the new page, and that a program which adds 3 is refused.
- `examples/run.py all`: 28 of 28 `MATCH`.

## My lines, which need another reader

- `Shelf/First.lean`, all of it; `Behaves.any_run` and `Behaves.cast` in `Shelf/ProofTools.lean`.
- `Shelf4/Carry.lean`: the definitions `on4`, and the statements `same_runs`, `Behaves.carry`, `returned_back`. `Shelf4/First.lean`.
- In both `Audit.lean` the section 01 to 05; in both `check.py` the row for 05, `first` and the new faults; in `e4/1` the function `check`.
- `PROVED.md`, and the paragraphs on 01 to 05 in both READMEs.

Lessons: before you add a guard, plant the fault it is for in the state without it; mine for three theorems on 18 turned out to stand there already. And ask a lay reader what they'd see if the claim had been weakened: the page showed that a proof passed, but not of what.
New ideas: PROPOSED (1) carry 06, 07, 09, 11, 12 and 14 over to edition 4 with `returned_back` and `Behaves.carry`, a few lines each (reference/lean/E4-shelf) · (2) run each program of the folder on the evaluator at exactly Lean's price and at 1 less, as tools/against_lean.py does (both checks) · (3) try edition 4's `borrow` for `Meaning.lean` and `Reading.lean`, which stand twice (reference/lean/E4-shelf)
