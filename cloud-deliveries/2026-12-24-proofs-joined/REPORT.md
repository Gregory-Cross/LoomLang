# The proofs of both editions, one series each

- **Edition 3: GO.** Six patches in [e3/](e3): programs 12 and 14, program 10 for every input, one check for nine programs, the page for users, the guard. They can go in now.
- **Edition 4: GO after the freeze**, STOP until then. Six patches in [e4/](e4): one folder `reference/lean/E4-shelf` for programs 08, 10 and 13 and the cost limit of 08.
- **Second reading: no theorem and no definition is wrong.** Two slips on the pages said something false; both are mended ([READING.md](READING.md)).

Order and commands: [INSTALL.md](INSTALL.md). Edition 4's series now needs edition 3's.

## Still open

1. **A reader for my own lines**, few: see the end.
2. **Owner:** does [TABLE.md](TABLE.md) go on the front page? And the public sentences of the two earlier packages; they still apply.
3. **The second guard, `pins.patch`** of the branch second-reader, isn't in: its author asks for another reader first. It closes ways that the guard leaves open and names. It would touch `Audit.lean`, `check.py` and `README.md` of E3-shelf, and must be fitted to nine programs. So must `fingerprints.patch` (`README.md`, `check.py`); its branch, guards-last-lines, had no report when I looked. The lists of both know seven programs.
4. **Edition 4's check has no guard.** The same few lines would do. I left them out, to keep my lines few.
5. NOT RUN: Windows and macOS; `elan` (I used Lean's archive 4.34.0 from its GitHub releases).

Written 2026-12-24T12:48:43Z. SOURCE, run or read here, unless marked.

## Edition 3

- **Program 10 now has its theorem for every input** (`ShelfPell.everyRun`), as on edition 4. The proof stood in edition 4's folder, 264 lines. With what edition 3 already had it takes 72 (`Shelf/Pell/Any.lean`).
- **The guard** is the version of second-reader, whose report came while I worked. As sent it would have stopped this series: it refuses two honest things in 12 and 14 (a `Decidable` instance and `deriving DecidableEq`), and deletes a reader that the page for users and edition 4's check need. My fitting allows `Decidable`, since two such instances never differ, and keeps the reader.

## Edition 4

- One folder, one check, one README; one name for each file in `data`, that of the shelf.
- **Three things stood twice and stand once now:** how a value of edition 3 is written in edition 4 (`lift` and `trans`), a lemma on case forms, and program 10 of edition 3.
- **The programs now also ran on edition 4's evaluator**, for the first time: six inputs, each with the answer and the price that Lean proves ([log](logs/evaluator4.txt)).

**If edition 4 changes a word before its freeze:**

| Change | What must be fitted |
|---|---|
| wording of the page only | nothing here; the quotations and pins in `reference/lean/E4` |
| a price | tried with the product, 1 work more ([log](logs/price-changed.txt)): `Prime/Proved.lean` (two example prices), `Pell/Prices.lean`, `Cost/PriceBridge.lean`. Then the formula in `Cost/Size.lean`, its table and the prices in the README. For `xor` also `Code/Prices.lean` (INFERENCE). What a yes means doesn't change |
| what an operation returns | INFERENCE: `Prim.lean` and the proofs of the programs that use it |
| the name of an operation | INFERENCE: the three files in `data`, the three `Program.lean` |

## Do the two folders say the same in the same way?

Yes for 08, 10 and 13: the same statements, the same names for them but `everyRun` (edition 3) and `smallestRun` (edition 4) on 10, the same order in both audits, one form of check. Differences that I left, since they aren't short:

- `check.py` stands twice; about 100 lines are the same.
- `Meaning.lean` and `Reading.lean` stand once for each edition, equal but for the edition's name.
- The arithmetic of polynomials stands three times in 12.
- The guard's audit has its own copy of the reader of the shelf's files, on purpose.
- Only edition 4 has a cost formula for 08; only edition 3 has program 09 with inputs of the documented form alone.

## Checks

| | From nothing, one thread | Axioms | `leanchecker` | Faults noticed |
|---|---|---|---|---|
| edition 3, five patches | [passed](logs/fresh-e3.txt), 8 min 5 s | Lean's three | 67 files | |
| with the guard | [passed](logs/fresh-e3-guard.txt), 6 min 34 s | Lean's three | 67 files | [58 of 58](logs/faults-e3.txt) |
| edition 4 | [passed](logs/fresh-e4.txt), 8 min 31 s | Lean's three | 58 files | [28 of 28](logs/faults-e4.txt) |
| page for users | [passed](logs/page.txt) | Lean's three | | [10 of 10](logs/faults-page.txt) |

- **Two old faults had been counted for the wrong reason:** the build stopped before the audit that they were meant to try. Both reach it now, and the check demands that.
- Each patch builds by itself without a warning, with kept modules ([log](logs/each-commit.txt)). The sixth changes no proof file.
- Under `core.autocrlf=true` the installed files are the same bytes as my working tree, with no CR in them ([trees](logs/trees.txt)).
- The fresh reader of the pages was a subagent; all judgments are mine.

## My own lines

- `e3/03`: `Shelf/Pell/Any.lean`, from `loop_shape` on (41 lines; `main_bad` before it is older).
- `e3/04`: in `check.py` the table of programs, the demand that mended faults build, and one fault; in `Audit.lean` one example on 10 and one sign on 12.
- `e3/06`: the line on `Decidable`, and the kept reader.
- `e4/`: `Shelf4/Content.lean`, the last 14 lines; the changed lines of `Pell/Bridge.lean`; two faults; in the README the table of what is saved.
- `e4/06`, [TABLE.md](TABLE.md), and the sentences where the pages were joined.

Lessons: a fault that should reach the audit counts only if the build passed first; let the check demand it, or a warning hides that the audit was never tried.
New ideas: PROPOSED · move `returns7` and `refuses7` of 08 into a file of prices, as 10 and 13 have it, so that a changed price stops no theorem on meaning (reference/lean/E4-shelf) · run each program of `data` on the evaluator in the check, tools/evaluator4.py does it in a second (reference/lean/E4-shelf/checks) · before a price is changed, change it by 1 in a copy and list what breaks (edition work).
