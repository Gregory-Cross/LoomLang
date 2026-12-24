# Four deliveries for visitors, read

## Verdicts

| | Delivery | Verdict | What may be said in public |
|---|---|---|---|
| A | negative numbers, 0641 and 0644 | **Take the ten definitions, mend the rest.** They are right. But the proofs spoke of the library alone, not of a visitor's program, and the page couldn't be followed | "Ten small definitions compute with negative numbers in edition 4. By its written rules it is proved that they are right in every program that has them unchanged." |
| B | Euclid as an exercise, 0636 | **Mend.** Good question; the solution borrowed a finished proof, which teaches nothing. Exercise, hints and solution are new | "The page on proving a program ends with an exercise: the greatest common divisor, for every pair of numbers." |
| C | the price claims, 0643 | **Take two of its points, in my wording; leave the rest.** Its patch would fill the pages with ratios | nothing new; two sentences no longer mislead |
| D | an allowance for colourings, 0639 | **Take, with another sentence.** The proof holds, for right evidence only | "For program 21 there is a proved number that is enough if the evidence is right. If a run with that much stops, the evidence isn't right." |

Reasons and numbers: [READING.md](READING.md). What I wanted before I opened them: [WANTED.md](WANTED.md).

## Open

1. **The owner's five questions**, below.
2. **My own lines need a reader:** the proofs in `Shelf4/Signed`, the file `Shelf4/Colours/Allowance.lean`, both new pages' texts, and the solution of the exercise. Lean has checked the proofs; that the statements say what the pages say, only I have read.
3. The 30 files in `Shelf4/Colours/Price` are the outside author's, some 2600 lines, hard to read. They are as delivered but for file names, printed checks and Lean's style warnings, which are switched off there. I read the statements that lead out of them, not the way.
4. **D for wrong evidence isn't proved.** In 57 runs the number was enough too.
5. The line for `allow.py` waits for that command, which isn't in the joined series ([with-allow](with-allow)).
6. The base is the unfinished delivery `third-reader`. I tested on its state `a6455a55`; on `4577f843` I only applied the patches. A real freeze of edition 4 may still change things.
7. A new edition with whole numbers below 0 is being prepared (`integers-ready`). If it comes, the page for A must say which of the two to use.
8. **NOT RUN:** Windows; a browser; the patches together with `guard-exit`; `check.py --fresh` with only some of the patches in; the whole old list of planted faults; the visitors' walk after the last mends; people as visitors.

## The owner's questions

| Patch | Question | My lean |
|---|---|---|
| p | May visitors get a page and a file with which their programs compute with negative numbers? | yes |
| q | May the page on proving a program end with an exercise, with its solution in a file beside it? | yes |
| r | May two sentences on prices be put right, one on comparing numbers and one on long lists? | yes |
| s | May program 21 say how much to allow, for 2600 more lines of proof and some five more minutes in the check of that folder? | yes, but it is the first to drop if the folder should stay small |
| t | May the page on counting primes stop comparing with a program that nobody can look at? | yes |

One small patch without a question goes before them: the README of the proofs says "some ninety faults" in place of a number that every new one changes.

## The patches

In [series](series) and [owner](owner); how, needs and tests: [INSTALL.md](INSTALL.md). All of them give the tree `5a9288d96a22573e57c5b97078c3eb25000c6da2` on `4577f843`, and `ad60e29822a02b77df52cc30cc72014e9604926d` on `a6455a55`, on the stand-in for the freeze. p to t can be chosen one by one: all 32 choices apply.

**Where a visitor meets them:** A from the front page and from *Write a program*, where the pages said "There are no negative numbers"; B from the front page and at the end of *Prove a program*; D on the page of program 21.

## What was run

SOURCE, on the finished tree at `a6455a55` unless said otherwise. Logs: [logs](logs).

| | Result |
|---|---|
| `E4-shelf` from nothing: build, statements, axioms, programs, kernel | 165 files passed, 23 min; 5373 theorems, none on more than Lean's three axioms; no old fingerprint moved |
| Ten definitions as delivered, against Python | 9902 answers in 1000 questions, 0 wrong |
| The same in the new file, with the new test | 9930, 0 wrong |
| All commands on the pages | 550 as printed, 0 not |
| Page on proving, with the exercise | as it says |
| Dot's own Lean for A and D, before any change | builds, no `sorry` |
| **Planted faults** | A: 3 in Lean, 2 in the delivered file, 3 in the new file and page. B: 2. C: 2. D: 2 in Lean. All noticed, each test seen healthy first. One more for B changed nothing at the first try, so it proved nothing; planted properly it is among the 2 |

**The visitors** ([VISITORS.md](visitors/VISITORS.md)), two subagents, not people: one wrote a program with signed temperatures from the pages alone, three runs as predicted. The other proved the exercise in 26 lines without opening a hint, so no visitor has tested the hints.

**On the way:** the first state of `third-reader` that I took had an out-of-date fingerprint for `Circuits.raw_returns`. Its next state has the right one.

Lessons: ask of a proved library whether the theorem still holds when somebody else's program stands around it; and look whether a planted fault is really in the file before believing that a test missed it.
New ideas: PROPOSED (1) state theorems on reusable definitions for every program that has them, as `Has` does here (reference/lean) · (2) turn "enough for right evidence" round, "a stop shows that the evidence is wrong", for every certificate program with an allowance (examples/allow.py) · (3) a script that takes the definitions of one file into another, with the pool entries that they need (docs/start)
