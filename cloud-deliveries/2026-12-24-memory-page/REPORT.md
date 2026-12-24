# The memory limit page, read before the owner sees it

**Verdicts**

- **RETURN for the page of DOT-0563, for its wording and not for its numbers.** The count is sound: four evaluators agree on it. But a record can't be written from the page in three places, one of its lists contradicts edition 4, and it calls something DECIDED that the register leaves open. **[PAGE.md](PAGE.md) is the mended page** (14 KB, was 16.6; [PAGE.diff](PAGE.diff)). No number of the count changed. A fresh reader worked five programs from it by hand, all right, and found nine points; those are mended, and the mends have had no reader.
- **One thing that nobody had told the owner.** By the page, two definitions that call each other in last place need more with every turn: 879 cells after 100 turns, 4,295 after 400. Edition 4 lets just such programs run without a deeper stack. The rule "a call in last place replaces its caller" needs 15 and 19, and is the shorter page. It is now answer B of question 2, and my lean.
- **Three questions, not four.** The fourth, on older images, falls away: its repair is already in the installs on which edition 4 is built. [ANSWERS.md](ANSWERS.md)
- **[OWNER.md](OWNER.md) is new**, one page. Two lay readers, one after the other; the second retold all three questions rightly. I shortened it after that and changed some words, which nobody has read since.
- **The proof is right, and the Lean statement says less than the page.** See 5.

**Still open**

1. **Owner:** the three questions. My leans are 1 A, 2 B, 3 A. The mended page is written for 1 A, 2 A, 3 A, which is what was built and tested. ANSWERS.md names the sentences that change for each other answer.
2. If 2 B: nobody has built it. The evaluator must let go earlier than it does today. NOT TRIED.
3. The register needs its row that the limit comes after edition 4. Publicly it has "after edition 3".
4. The descriptor of a4-live and its digest don't exist yet.
5. Lean is NOT RUN here: its download is blocked in this environment.

## 1. The page alone

I had opened the worker's counter before I wrote one, so a subagent who saw only the page and editions 3 and 4 wrote it: [blind/blind.py](blind/blind.py), sealed before any comparison. It got every printed number, and had to choose in nine places ([blind/CHOICES.md](blind/CHOICES.md)). Those that matter, all mended:

| Finding in the page of DOT-0563 | What it does |
|---|---|
| "every other operation that forms a value" is sized, so 0 shifted left is too. Edition 4 has it paired | other fragments and holds |
| after a refusal by L: is a Release written? | other bytes. The evaluator writes one |
| the accesses of a failure, and whether pairs stay [work, construction] | other bytes, or a guess |
| "No handover from the first frame" beside "jump" | the entry calling itself: 1, or 1, 1+3 |
| the dividend of a division by zero stands in the list of what counts 0 | 5+3, 8+1, or 5+3, 4+1 |
| "DECIDED · in the edition after the seven operations" | not in the public register (DECISIONS.md, 923) |
| its base is the last but one page of edition 4 | no number changes |
| no example catches a forgotten binder of a branch, or variable of a head that is only a variable | two examples added |

The fresh reader of the mended page found besides: the claim that a loop by jumps never grows was mine and false; MEMBERS has rows that the list replaces too; whether an earlier argument's walk counts.

## 2. Four evaluators, 3,000 starts

SOURCE, `results/compare.txt`, `compare-mended.txt`. The blind one, `alive.py` and `count.py` of DOT-0563, and **the OCaml evaluator itself**: I fitted the limit of the first draft to the final edition 4 (`limit-on-final-e4.patch`, one conflict), which nobody had done.

- **3,000 starts, 10,575 checks, 34,673 events, no difference** in checks, events, payments, `largest_alive` or end. 1,367 end by L, 390 by a planned stop, 278 for work or construction, 92 without a rule that fits. 569 make a call of another definition in last place, 184 a jump, 88 a division by zero; each new operation is in 212 to 406; 106 have a shared part in the answer.
- **18 planted faults, 17 seen** (`results/faults.txt`). The 18th, operands that go before the result is held, can't be seen: no event stands between. One is seen by a single start (the dividend of a division by zero let go), so that corner is thin.
- All 22 examples of the mended page give the page's numbers in all four, and one changed number was noticed.
- **The evaluator wrote the accesses of an answer in another order than the page**: 176 of 544. Mended in the patch; 1,354 of 1,354 now agree, and the repository's kept test passes. That test looks at edition 3 only.

## 3 and 4. The questions, and the count

[ANSWERS.md](ANSWERS.md): what changes, what is open, what is missing. Working room is settled by an earlier decision (it is paid as work). Input needs no rule, only an honest sentence. Output is question 3.

[COUNTS.md](COUNTS.md): the strongest case against. **It is the right count, under the wrong name.** It is the same for every build and catches programs that hoard. But a program that hands back 100,000 digits needs 1, one field counts as one digit, and 200 waiting calls make a record of 64 MB at a count of 2,151. Call it what is alive, not memory.

## 5. What a refusal says of larger limits

- **The proof on paper is right.** Checked on 399 drawn programs at every L from 0 to a little above their need, 4,759 runs: the same refusal comes back exactly for M ≤ L < F, and nowhere else (`results/plateau.txt`).
- **Plateau.lean** is about finite lists of numbers. `complete_iff` and `refusal_plateau` say what the page says of a finished and of a refused list. Three things it doesn't say: that M−1 fails at the *first* request of M; that outside [M,F) the end is another one; and that a run is such a list, whose requests don't depend on L. The last is the real content and stands in PROOF.md in words. The first two hold on every list of up to 5 requests from 1 to 5 (31,248 cases). I read the Lean text and didn't run it.
- **For a user:** a refused run tells what its next step needs, not what the program needs. The page now says so.

## 6. Cost

[COST.md](COST.md). About 200 lines in the evaluator, 185 to 305 in compiled programs with 410 for tests, 100 to 200 documents, one theorem of the Lean part anew. **The risk is the compiled programs:** today they may let go too late and no test notices, and with the limit that becomes a wrong stop. The comparison of drawn programs has to come first.

## NOT RUN

Lean; Windows; the pinned build and the source gate, whose tables aren't made for my patch (I built it with the digest checks off); the 13 suites and the sealed set of edition 3 on the fitted evaluator; the observer linked-exact; any compiled program with the limit; answers 1B, 1C, 2B and 2C in anything but a counter in Python; bytes a cell, which are the first draft's.

`tools/` needs `LIVE_EXE`, the path of an evaluator built from the patch, on main c6ef29ca with the patches of `three-installs` (all but 04) and patch 1 of the final edition 4 series (`tools/build_nopin.py` makes a start script without the digest checks). `compare.py` also needs `blind/blind.py` beside it, and the examples of `names.py` need the folder that `examples/run.py all --prepare --records` writes.

Lessons: agreement of evaluators says nothing about a rule that all of them share; the growth of calls in last place showed only when one program was run at 100, 200 and 400 turns, so run every count at three sizes before asking whether it is the right one.
New ideas: PROPOSED · print `largest_alive` and the size of the input in the quick start (docs); let a page's examples be read and run from the page itself, as `tools/page_examples.py` does (every edition page); give a lay reader each owner page before the owner gets it, it takes a minute (cards); a kept test that a loop of two definitions behaves as the page says at three lengths (evaluator, compiler).
