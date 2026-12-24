# Three deliveries for mathematicians, read

## Verdicts

| | Delivery | Verdict | What may be said in public |
|---|---|---|---|
| **A** | 0657, linear inequalities with evidence | **Mend, then take**, as program 24 in a new and shorter form. Its mathematics is right and no wrong evidence got through. But its theorems speak only of inputs that already have the right form, the best value takes two runs that no theorem joins, and nobody could type in his own rows | "For linear inequalities and equations with fractions, this program checks evidence that there is a solution, that there is none, or that a claimed best value is the best. By the written rules of edition 4 each yes is proved right, whatever input the program gets, and every system has evidence for one of the first two." |
| **B** | 0655, the proofs of 14, 12, 09 and 11 for edition 4 | **Take the claim, leave the script.** All four statements hold on edition 4. Neither borrow nor copy: the list of third-reader already has a theorem that carries every program of edition 3 over; 208 lines in place of a second reading of 10,864 | "What is proved of programs 01 to 14 by the rules of edition 3 holds by those of edition 4 too, at the same prices." |
| **C** | 0650, how much is always enough | **09: take**, with one short formula for its three kinds of certificate, right or wrong. **13: take 0650's bound**, with a new one-line formula, in place of fractions-read's patch v. For 11 and 20 it proves nothing | "For the programs on shortest walks and on the least distance of a code, a one-line formula says how much allowance is always enough, whether the certificate is right or wrong. That is proved by the rules of edition 3." |

Not to be said: that 24 solves, or decides about whole numbers; that 11's graph can be drawn; that an allowance says anything about seconds, memory or the length of a record; that the evaluator, a compiled program or `run.py` is proved.

## Open

1. **The owner's four questions**, below.
2. **One program or two?** `algebra-read` (8e34f461) offers a program 23 for equations alone, proved for every input too. 24 answers those questions as well, for 2 to 7 % more work. My lean: 24 alone. **Its patches came when mine were done, and nobody has joined the two sets.** None of its five goes onto third-reader's list, with or without mine: they were made for the older list of last-reader. Somebody has to fit them. Only one overlap is more than a clash of lines: it writes a new program 12 for edition 4 with its own proof; my patch w says that the shelf's old 12 is proved there too. Both are true, but the pages must say which program they mean.
3. **My own lines need a reader:** the statements about 24 in `checks/Audit.lean`, its page, `find.py`, and the ten lines in `run.py` that make whole numbers of a question. Lean has checked the proofs; that they say what the page says, only I have read. The statements of B and C were read by me and by the subagent that wrote them.
4. No price is proved for 24. The base is a stand-in: edition 4 isn't frozen.
5. **NOT RUN:** Windows; the whole old lists of planted faults with these patches in; together with the patches of `algebra-read` or fractions-read's u; the visitor's way after the page was mended; a person as visitor. B: 06 and 07 aren't written out for edition 4.

## The owner's questions

| Patch | Question | My lean |
|---|---|---|
| `y-2-inequalities` | May the shelf get a program that checks whether linear inequalities have a solution, and whether a claimed best value is the best? | yes |
| `w-2-pages` | May the pages of programs 09 and 12 say that their proof holds for both editions? | yes |
| `v-allowance-of-13` | May the page of program 13 say how much allowance is always enough? | yes |
| `x-allowance-of-09` | May the page of program 09 say how much allowance is always enough? | yes |

Three more patches need no yes. Order, needs and tests: [INSTALL.md](INSTALL.md). All seven go on after third-reader's list and give the tree `459d0cb45cd7f1946b440242cb547927f264a5d5`.

## The answers in short

**A** ([page](a/README.md), [my proof](a/PROOF.md)). The evidence is enough in every case: strict rows (0 < 0 counts only if a strict row has a multiplier above 0), equations, no unknowns, no rows. The delivery's theorem is a typed one; the new one holds for every input, allowance and schedule. 13 definitions in place of 37, about half the price. The example: the cheapest food that meets three needs. The rival solves by a simplex method in whole numbers, and only its arithmetic is counted: for 2 and 3 unknowns it is cheaper than the check, for 6 and 12 dearer. The visitor, a subagent, made one question of each kind by hand and got all three right at the first try; what it missed is on the page now.

**B** ([page](b/README.md), [table](b/TABLE.md)). It is the same theorem, about the shelf's file as edition 4 reads it. If somebody changes a comment or a proof in edition 3's folder, 0655's check fails and the new one passes, as it should; a changed statement or program is noticed by both. One thing can't be carried: `read` and `change` of 14 inside somebody's own program for edition 4. That text is borrowed with the tool that edition 4 already has. For the day after next: when edition 3's folder is fixed, what is carried can't drift. Only if the folder were to be dropped would somebody have to copy.

**C** ([page](c/README.md), [three bounds](c/THREE-BOUNDS.md)). The bound for 09 asks only for the form: S, T and P with n numbers each, and edges between points. For 13 the new line's work is never above that of fractions-read's formula and up to 43 % below.

## What was run

SOURCE, Linux, four processors, several things at a time, so seconds are rough. Logs: [joined](joined), and in each folder.

| | Result |
|---|---|
| All seven patches, `E4-shelf` from nothing | 140 files passed, 123 guarded theorems, Lean's three axioms at most; 15 minutes, 3.9 GiB |
| the same, `E3-shelf` | 111 files passed, 71 guarded theorems; 14 minutes, 3.8 GiB |
| Shelf; pages | 55 of 55 `MATCH`; 544 as printed, 0 not |
| A: my 30 questions and 13 wrong pieces of evidence | 0 wrong, for the delivery and for the new form; 23 more inputs of a wrong or odd shape for the new form, 0 wrong |
| A: 600 drawn systems, half of the evidence damaged, against Python's fractions | 0 judged otherwise |
| A: planted faults | 13 of 13 in the program, 6 of 6 in Lean and its files |
| B: prices on the evaluator; planted faults | 24 runs, 0 wrong; two for each program, all noticed |
| C: runs with exactly the formula | 420 of 09; 120 of 13 with the sharper bound under it; 210 more of my own with the two formulas: none without an answer. One unit less than the price stopped 24 of 24 |
| C: planted faults | 6 of 6 noticed, each patch alone; five of them once more with all seven patches in, noticed |

**What each costs the check of its folder**

| | Folder | From nothing, before | after | Memory |
|---|---|---|---|---|
| B | `E4-shelf` | 10.6 min | 14.5 min; four of them are edition 3's own proofs of the four programs, which this check now needs | 3.8 to 3.9 GiB |
| A, after B | `E4-shelf` | 14.5 min | 15.3 min | the same |
| C, both programs | `E3-shelf` | 12.5 min | 18.8 min in one run, 14.0 in another | 3.8 GiB |

**What went wrong on the way.** Two of my own fault counts were worth nothing and were thrown away: in the first, six of nine "faults" only made a program that the edition refuses; in the second, tests that ran side by side changed each other's input. I read the author's proof of A before mine was written out in full; only its idea was pushed first.

All readers here are language models. No person has read these lines.

Lessons: look for the theorem that covers all cases before you move one case (B's 10,864 lines were one theorem that was already there), and when a fault breaks more tests than it can reach, distrust the test before you trust the count.
New ideas: PROPOSED (1) give one shelf program for "no solution" of any linear system and drop the narrower one, so that visitors choose by question, not by program (examples) · (2) let `check.py --faults` say for each fault whether the faulty program was let in at all, so that an inadmissible one can't count (all checks) · (3) carry the two allowances of C over to edition 4 by `Behaves.carry`; it should take a few lines (reference/lean/E4-shelf)
