# Four new programs: two for the shelf

**Take A and B. Leave C and D.**

| | Program | Verdict |
|---|---|---|
| A | How many colours does a map need? | **On the shelf, as 21.** The open proof about the program is done: a `1` is right for every input, and exactly the right evidence gets it |
| B | Do two circuits always say the same? | **On the shelf, as 22.** Proved both ways: a yes is right, and a no names an input on which they differ. The run at 16 inputs does finish, in 107 s; the 60 s were the delivery's own limit |
| C | The 42 points with fewer steps | **Not on the shelf.** Its yes isn't proved, and with one wrong entry in its table it says yes to a graph that has five points all joined, while the 42-point run looks the same as before. The older, proved program can be repeated by everybody too: the plain evaluator needs three to four minutes |
| D | The greatest common divisor with its reason | **Not on the shelf.** Right, but no reason to come and see. It isn't true that Euclid costs a ninth: that was his luckiest pair. On 100 of 100 drawn pairs of 64 binary digits the certificate was cheaper, by about a third |

One sentence for each that a mathematician can sign, what is proved, and what is only tried: [02-VERDICTS.md](02-VERDICTS.md). What I wanted before I opened them: [01-EXPECTED.md](01-EXPECTED.md). Patches, order and tests: [INSTALL.md](INSTALL.md).

## Questions for the owner

| | Question | My lean |
|---|---|---|
| 1 | May the program about maps go on the shelf? Four countries that all touch each other force four colours; for Nevada and its neighbours four are needed too, and the page says honestly that this kind of evidence can't show it. (`owner/j`) | yes |
| 2 | May the program about circuits go on the shelf? It compares two ways to work out the carry of an addition and finds the one forgotten gate, at 5 + 1. It is a cousin of the sorting networks (18), so if you want only one new program, take the maps. (`owner/k`, needs 1) | yes |
| 3 | May visitors be told how to repeat the run on 42 points themselves? One command and three to four minutes. (`owner/l`) | yes |

The proofs (`series/13`) need no decision about the pages and can go in with the series.

## What was run, on the tree with all patches

| | Result |
|---|---|
| 300 drawn questions for each of the four, judged by my own Python | 1200 of 1200 right |
| three faults planted in each of the four programs | 12 of 12 noticed |
| the proofs of `E4-shelf` built from nothing | 116 files passed, Lean's kernel read them again, no older fingerprint moved |
| axioms, file by file, for the ten new files | only Lean's three ([logs/axioms-by-file.txt](logs/axioms-by-file.txt)) |
| faults planted for 21 and for 22, three of them in the proofs each | 5 of 5 and 5 of 5 noticed |
| the whole shelf; the visitors' pages | 50 `MATCH`; 168 as printed, 0 not |
| the four new inputs, compiled on Linux as a trial | 4 of 4 records equal in every byte |
| the general 42-point run with the plain evaluator | `ramsey.0(⟨⟩)` at the price on its page, 220 s |

An outside reader who hadn't seen the work read both pages. The reader found no fault in a theorem, but two false sentences of mine: my first "fast" circuit wasn't fast, and `run.py` stops at 13 input lines, not 14. Both are mended, with a new second circuit. After that only pages, inputs and prices changed, no Lean file; shelf, pages and compiled runs were run again.

## Still open

1. **Another reader for my lines**: `Shelf4/Colours/Scans.lean` and `Proved.lean`, and the second half of `Shelf4/Circuits/Answered.lean`. The reader above read statements, not proofs.
2. **Prices of 21 and 22 are measured, not proved**, and so is what the answers 2 to 5 of 21 stand for.
3. NOT RUN: Windows, a browser, the checks of `E3`, `E3-shelf` and `E4` (nothing there changed), and the other 69 planted faults of `E4-shelf`.
4. `run.py` gives no answer when a number in the record has more than 4300 decimal digits. That is Python's limit, not Loom's, and may meet other programs of the shelf too. Not changed.
5. The proof of the general 42-point program is still only on the branch `dot/0612`. That is worth more to a visitor than C.
6. I read the parts of the four deliveries that the verdicts rest on, not every log and binding.

Lessons: before a run "doesn't finish" or a way is "nine times cheaper", ask whose limit it was and which example: three of the four cards carried such a sentence, and none held.
New ideas: PROPOSED (1) every program that carries a table gets a test in which each entry is wrong once; a run that still looks the same shows what only a proof can guard (all checkers) · (2) a price comparison names its best and its worst case, not one pair (prices, EDITION-4.md) · (3) program 20 with "jump to the next candidate": every graph as before, less than half the calls (`ramsey-compiled`, SHORTER.md, step 1) · (4) let an outside reader test a page's story, not only its numbers: here the numbers were right and the story was wrong (all pages)
