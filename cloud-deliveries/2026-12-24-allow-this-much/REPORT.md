# Report: allow this much

## Verdicts

| | Delivery | Verdict |
|---|---|---|
| A | `dot/0620`, how much must I allow | **Taken, mended.** The allowance for 14 as it is. The one for 03 proved anew, sharper, and on the shelf's own program: 0620 needs a file that no series has. Its table and `grant.py` are replaced by `examples/allow.py`. Not taken: a bound for one definition inside 12, which helps nobody; and an "extra 1 work" for 08 that comes from a fault planted on purpose in `check.py` |
| B | `dot/0623`, prices of 18 and 19 | **19 taken, mended. 18 not taken.** Both prices are right, and both are functions as long as the run. For 19 it is at least a formula about this program. For 18 it is the run itself without its record. So I added what a user needs: a short formula for each, proved |
| C | `dot/0625`, a worked example | **Not taken.** Sound and honest, but one line of algebra settles the question for every n, and nobody could repeat the work from the page. A better question is sketched, with a program that runs and a proof that Lean accepts |

**The prices for all primes below a million are as good as certain** as numbers of the written rules: 5,799,332,417 work and 1,384,667,438 construction. No evaluator has run it. Details: [02-COMPARE.md](02-COMPARE.md).

## Open

- No proved number for 08 on the shelf (edition 3; the proved formula is for the edition 4 program, which the shelf doesn't have), 09, 10, 11, 12, 13, 15 and 20.
- `allow.py` was tested, not proved: its formulas and 19's price gave what the Lean definitions give on 360 random values, and for 252 inputs the evaluator paid the counted price to the unit and stopped with one unit less; where `allow.py` named an allowance, for 179 of them, it was enough.
- Windows: NOT RUN. A run of a million: NOT RUN. The full lists of planted faults in the two `check.py` (87 and 71): NOT RUN, only the four new ones.
- The short formulas for 18 and 19 were written by two subagents. I read their statements and definitions, rebuilt them, put them into the audit in plain words, and planted faults. Nobody else has read the proofs.
- My patches stand on the series of `claude/cloud-2026-12-24-after-the-freeze`. That delivery is finished at `ab6b1f8e`; its patches are the same as at `3598fc32`, where I took them. If the freeze of edition 4 changes a price, all of this has to be proved again.

## Questions for the owner

1. **Shall visitors get the command `allow.py`?** Before a run, it says in one line how much to allow, or that nobody has proved a number. It changes five pages: the shelf's and those of 03, 14, 18 and 19. My lean: yes.
2. **Shall `run.py` ask it by itself and fill in the allowance?** My lean: no. Whoever runs a program is to say how much it may do; a command that fills the number in takes that away, and hides that for half of the programs nobody knows it. Instead `allow.py --write` puts the number into a file that you hand to `run.py`. If you want more, one line after `Stopped` could point to `allow.py`.
3. **Shall program 08 for edition 4 go on the shelf beside the old one?** It is written, proved and cheaper, and it is the only way to a proved allowance for a prime certificate today. My lean: yes, later, as an own patch.
4. **Shall somebody write the page on the greatest common divisor?** [The sketch](sketch/PAGE.md) is there. My lean: yes, in place of the difference of squares, and as an exercise at the end of *Prove a program* rather than as a third long page.

## What was done

1. [01-BEFORE.md](01-BEFORE.md): statements and sizes, committed before any delivery was opened. [02-COMPARE.md](02-COMPARE.md): the comparison. The allowances of A are numbers that a person can work out. The prices of B aren't.
2. Lean 4.34.0, built from the sources, nothing taken from the deliveries' caches. `check.py --fresh` with the patches in: `E3-shelf` and `E4-shelf` passed, the kernel's second reading included ([logs/fresh.txt](logs/fresh.txt)). The wording of one planted fault in `check.py` was mended after that run; no Lean file changed. All theorems rest on Lean's three axioms at most: 3401 in `E3-shelf` and 3668 in `E4-shelf`, asked for each theorem. Planted changes: 33 of 33 noticed, three for each proof ([logs/planted.txt](logs/planted.txt)). In one of them, `count`, two changes break the proof's text already at its first step, so they show less; that these two changed formulas are really too small was checked with numbers. Four new faults of the harder kind, in which a statement is weakened and all proofs mended, are now in the two `check.py`; all four are noticed.
3. The million: see above and 02. The evaluator, given exactly the computed allowance, returned the right count and paid it to the unit for N = 300, 4000, 10,000, 30,000 and 100,000 (29 minutes, a record of 235 MB that wasn't kept): [logs/large.txt](logs/large.txt). A million would take about two days here.
4. `examples/allow.py`, in `owner/a-allow.patch`.

   ```text
   19-primes-below input-2.json | allow 388,020 work and 70,128 construction: always enough, proved
   08-prime-proof-tree input-1.json | no proved number
   ```

   `--count` adds up the steps of any program without an allowance and without a record. It gives all 45 frozen prices of the shelf in which the run ended, and for the 46th, which is stopped on purpose, what it would have needed.
5. [03-EXAMPLE.md](03-EXAMPLE.md), [sketch/PAGE.md](sketch/PAGE.md).
6. Patches: `series/`, `owner/`, [INSTALL.md](INSTALL.md). `check_pages.py` on the patched tree: 166 as printed, 0 not.

## Where the three disagree with our pages (7)

| Our pages, with the series of after-the-freeze | The deliveries | Now |
|---|---|---|
| "The prices of these programs can't be read off their pages" (`examples/README.md`) | for 03 and 14 an allowance can | the patch replaces the sentence |
| "Not proved: how dear 18 and 19 are" (`E4-shelf/README.md`) | the exact price of both is proved | the patch strikes it and gives the formulas |
| 08 in edition 4, n = 7: 14301 | 14302 | our page is right |
| edition 4 is frozen | A, B: "draft"; C: "proposed" | our pages are right |
| 06 and 07: prices proved in edition 3 | A: "edition 4 only" | our pages are right |
| 17: 128 · (n + m + 10) · (4 + (m + 1)(b + 6)) | the same | agrees |
| 18, 19: 12110, 12348, 10984, 175020 work | the same | agrees |
| 18: "9 wires went through and 10 didn't" with `run.py` | 17 wires cut off after 60 s, without a record kept | no contradiction: two different limits |

Lessons: a planted fault in a checking script can be read as a theorem by the next AI, so mark its text as false on the line itself; and a formula that passes every test up to 12 wires was still wrong for long networks, which only the proof showed.
New ideas: PROPOSED: let `allow.py --count` run in the browser page, so that a visitor sees the price before choosing an allowance; PROPOSED: a proved short formula for 15 and 20 next, since their inputs have one obvious size; PROPOSED: use the counter of `allow.py` as a third, small reader of the price list beside the two evaluators.
