# A and B, line by line

SOURCE unless marked. Three subagents read the lines, each those of somebody else; I read the statements in Lean and the patches 10 and 11 of A myself and judged the rest. Their reports, with every number and each mend as an old and a new text: [playground](reading/A-playground.md), [21](reading/B-21.md), [22](reading/B-22.md). All mends are in the list.

**No theorem is wrong, and no program gave a wrong answer.** What was wrong: five sentences on pages, two guards that were too thin, and tests that missed the borders they were for.

## A, second-lines

| Lines | Verdict | What was wrong |
|---|---|---|
| 06, the engine and the page | **GO, mended** | The engine is right. "The lengths of the two numbers alone fix all this" is false: 0 shifted by 1 has counters of 3 digits, 1 shifted by 1 has 4. Five faults planted at the borders of the limits weren't seen by any test; seven more cases see them (`owner/n-9`) |
| 07 and its form without g | **GO** | One leftover on another page: "To try it you need Linux" on *What edition 4 is good for* (`owner/nf`) |
| 08 | **GO, in another place in the order** | It clashes with program 21: section below |
| 09, begin with 4 | **GO, mended** | "were written for edition 3 and say so": the shelf's pages don't say so |
| 10, PROVED.md | **GO, mended** | "For them it is proved what a yes tells you" is too much for program 11 |
| 11, `enters_on4` | **GO** | Nothing. For every program, input and schedule both editions let the same in; in Lean `enters` means the profile `a3b-pair` |
| `apply_more.py` | **not used any more** | It is right on the tree that it was made for. With B before it, it stops at 08, and 09 to 11 don't go in (INFERENCE from its code) |

**Searched:** 23,400 pairs of numbers over the seven new operations, prices from the page = evaluator = browser engine; 450 drawn programs, 2,243 runs on both editions, with the exact allowance and one less; 2,184 refused runs: 0 differ. PROVED.md's sentence on the stop: seven allowances around the price of program 01, as it says.

## B, four-new-programs

| Lines | Verdict | What was wrong |
|---|---|---|
| `Colours/Scans.lean`, `Proved.lean` | **GO** | Nothing |
| `Circuits/Answered.lean`, second half | **GO** | Nothing |
| their lines in `Audit.lean` | **GO, mended** | Two theorems on 21 and three on 22 weren't written out once more, though the README says that each is. `raw_returns` could be weakened to say nothing, and the check passed. Now all are written out, and it is on the list |
| page 21 | **GO** | One sentence added: which fault is named if there are several |
| page 22 | **GO, mended** | "`run.py` answers up to 13 lines" is false for all but short circuits: with 13 lines two of 20 gates each already pass 64 MiB. "Anything else gets `truth.0`": not a case that the edition doesn't let in. Which digit of j is which line wasn't said |
| `owner/l`, the 42 points | **GO, mended** | `0` seconds stopped at once, and a huge number switched the time limit off without a word |

**What the statements say, unfolded.** 21: if any run, with any allowance and any schedule, returns 1, the rows are a graph on n points and k is its least number of colours; every input at all gets a number from 1 to 5, and 1 exactly for right evidence. 22: a yes means the same last line for *every* choice of 0 and 1; a no names a choice on which they differ; every right question gets one of the two. No hidden hypothesis in either. A wire that isn't there would count as 0 in Lean, but no right question can reach one.

**Is it the program on the shelf?** Yes. The shelf's file and the file of the proofs are the same bytes, and Lean compares that file whole with the program of the theorems. A change in the shelf's file, in both files, or in Lean alone was noticed each time.

**Searched for an input that makes the page false.** 21: 316,748 inputs, all graphs on up to 5 points among them, and wrong kinds; 864 of them on the evaluator. 22: 9,644 runs, up to 4 lines. No wrong answer.

## Where A and B collide, and with last-reader

| Place | Clash | Now |
|---|---|---|
| `examples/README.md` | A takes out "the browser runs only edition 3", B changes the numbers in the same sentence | A first; B's patch for that sentence goes in only without A's |
| the same page, `catalogue.json`, the digest in `run.py` | B's 22 could only follow 21, and both only the shelf ordered by interest | the shelf's lists are patches of their own, one for each case |
| page 22 | told visitors to allow 1000000000, which `run.py` refuses without h | 10000000; that is enough for 13 lines |
| `E4-shelf`: README, `Shelf4.lean`, audit, check, fingerprints | A, B and last-reader's program 20 | joined; seven tables and counts by hand |
| `PROVED.md` | A and last-reader mended the same sentence | A's words, which say more |
| the letter j | last-reader and B gave it to different questions | B's j, k, l are k, l, m; the browser is n and o |
