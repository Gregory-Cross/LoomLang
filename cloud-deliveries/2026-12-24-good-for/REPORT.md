# What edition 4 is good for: three examples read

## Verdicts

| | Verdict |
|---|---|
| **A**, the largest matching | **Right and well proved, but not an example for edition 4.** It uses `and`, `or`, `xor` only to join yes and no, which costs more than a choice in edition 3. Not on the shelf in this form. |
| **B**, rows as numbers | **Right, but its main claim is not.** "94.1 % less work" holds only against the author's own slow program. A plain program for edition 3 pays 5,664 where B pays 18,047, and B's slow one 302,660. What edition 4 does gain is the record: 4,644 lines against 20,342 at 64 equations. On the shelf, with that said. |
| **C**, a large prime | **Right, and the best of the three.** Same certificate, same checks: 10 digits cost 2,329,127 work on edition 3 and 251,714 on edition 4. A prime of 100 digits passes. On the shelf, first. |

No attempt got a false yes from any program. 51 attempts, all as predicted before (`02-predictions.md`, `results/mislead.md`). One is a trap: if n is given too large, B rightly answers a question that nobody asked (b14). The shelf's new input form refuses that.

## My choice (PROPOSED)

1. **C as 16-large-prime.** Everybody knows what a prime is, and the gain is large in work and in record.
2. **B as 17-rows-as-numbers**, with the claim "no solution" in front, and beside it the program for edition 3 that pays less.
3. **No third.** A should come back with a row as one number: 5 definitions instead of 16, and 4,234 work instead of 179,749 on the 7 × 7 graph (`tools/matching.py`, tested, not proved). Then it would be the best picture of the three.

**A's number is taken:** the series of eight patches already brings a program 15, `15-divisible-by-three`. And `git apply` refuses A's patches that add files, since a header line is missing; `patch -p1` takes them.

## What is open

- **For the owner:** does the page appear (patch 3)? May `run.py` allow grants up to 10^9 instead of 10^7 (patch 1)? The 20-digit prime fits the old limit, the 100-digit one doesn't.
- **For whoever makes the next B:** drop the index and give rows and marks as chains. "No solution" then pays about what edition 3 pays, with 33 times fewer lines at 128. Folding won't save the claim "solution": about 12 times dearer than edition 3 at 64 (INFERENCE).
- **For whoever joins the proofs:** in each of A and B four changes that empty a word or a statement pass the delivered checks. `proof-checks/` has pins that notice all eight. B's theorem has one direction only: nothing promises a yes to a right certificate.
- **When the shorter prime certificate comes**, the 100-digit run gets shorter, and program 16's inputs and prices change.
- The page says that the proofs "aren't in this folder yet". That sentence must go when they are.
- NOT RUN: Windows; the browser; the whole check of the 0585 folder; `compiler/check_pins.py` to its end, which stops on Linux before any patch of mine too ("unexpected scanner tool entry for gcc.exe"). B's bit programs at 64, and edition 3 beyond 10-digit primes, were not run either.

## Installing

On the base with the eight patches, in this order: `patches/01-large-prime.patch`, `02-rows-as-numbers.patch`, `03-page.patch` (only if the owner wants the page; the others don't need it). Messages in `01.msg` to `03.msg`, digests in `SHA256SUMS`. Tested in a fresh clone after each patch:

- `run.py all`: 32, 34, 34 lines, all MATCH.
- `docs/start/check_pages.py` after the third: 118 as printed, 0 not. With one digit of a price changed on the page: 1 not. It now takes about a minute longer, for the two long primes.
- `tools/shelf17.py`: 200 random systems through the shelf's input form, none differs from the mathematics; with the unknowns in the wrong order, 16 do. 8 wrong forms refused.

## The files

| File | What |
|---|---|
| `01-first-reading.md` | what yes and no mean, written before any report was opened |
| `02-predictions.md` | the attempts to mislead, before they ran |
| `03-numbers.md` | the runs, and the cheaper programs |
| `04-proofs.md`, `proof-checks/` | build, statements, planted changes, pins |
| `PAGE.md` | the page, PROPOSED |
| `patches/` | three patches |
| `tools/`, `results/` | scripts and raw output |

**The page and its strangers.** The first reader came away with four beliefs that aren't true or that nothing supports: checking a record is cheaper than running again; the proofs cover the rules but not these programs; a "fixed price" is a constant; `prime.0` may be a no. The page was rewritten. A second reader who hadn't seen it before had none of these; I then mended words that they found unclear. Nobody new has read those last changes.

**What the comparison of my first reading with the reports gave.** Their meanings of yes and no agree with mine. A's report itself says that it claims no gain from the new operations. B's says that its slower program isn't a lower bound, but not how far off it is. C's says how its primes were picked.

Lessons: when one author writes both sides of a comparison, write the slow side anew before believing the ratio; here it fell from 17 times cheaper to 3 times dearer.
New ideas: (1) a page or example on a row as a chain of cases, since a rule takes a digit off for nothing: for edition 3, in LONG-LOOPS; (2) pins that unfold every definition (`Iff.rfl`) for each proved program on the shelf, not only these two; (3) let each shelf page with a price claim carry the program it is compared with, as 17 does.
