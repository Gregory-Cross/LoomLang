# Independent reading of edition 4

| What | Verdict |
|---|---|
| **Patch 8** (page, MEMBERS, DIVISION, descriptor, WORDS) | **RETURN for one sentence**, mended by patch 10. All else passes, with nits |
| **Patch 9** (five decisions, test set) | **RETURN for the runner**, mended by patch 10. The five decisions are carried rightly, everywhere |
| **Meaning, prices and records of the edition** | **no fault found.** An evaluator written from the page alone writes the same bytes in 48,932 runs |
| **INSTALL.md, FREEZE.md** | **RETURN.** One expected answer fails as soon as main has moved. [INSTALL-CHANGES.md](INSTALL-CHANGES.md) mends it |

**The one must.** The page says that a cut-off last line counts for nothing and the whole lines before it are compared. The runner compared nothing: a wrong line followed by exit 3 was "incomplete". The two comparers do hold the cut line against the record. Three places gave three answers, and all but the comparers get frozen. [Patch 10](patches/10-broken-off.patch): what a run has written must be the beginning of the expected record.

**Still open**
1. **Somebody else has to read patch 10.** It is mine: two sentences of the page, the runner, five tests.
2. **The owner's word on the five sentences** ([JUDGING.md](JUDGING.md)). My lean: keep four, change the one of patch 10.
3. **The owner's word on two optional patches**: a test for the 8,000,000 digits, and five small clarifications of the page.
4. **Windows: NOT RUN**, nothing of it. The source gate's new number of open rows needs a yes or no.

Statements are INFERENCE from my own runs on Linux (OCaml 4.14.1, gcc) at commit 1e2c98c7, unless marked. The nine patches gave the trees that INSTALL names.

## 1. Blind

Three subagents had only the page and the pages that it cites.

| Reader | Result |
|---|---|
| twelve starts by hand | **12 of 12 records right, byte for byte** ([notes](blind/by-hand-notes.md)) |
| an evaluator from the page | equal on my 24 runs and on all 940 runs of the set that enter ([doubts](blind/evaluator-doubts.md)) |
| questions | no place where two builds that finish could write different bytes. One must, nine shoulds, about 15 mays ([list](blind/questions.md)) |

The reader's must is this: "refused" and "out of storage" look alike, and no sentence obliges a build to say which it was. I rate it a should. The page admits that nobody can tell, and no record depends on it. Patch 12 has the sentence.

It also asked for the input page's frozen bytes: `git show c1f40aeb...` gives the SHA-256 that the page names.

## 2. Patches 8 and 9

**The five decisions.** (1) R+1 and (5) R in place of 2R stand in evaluator, C text, planner, descriptor, DIVISION and tests. The older profiles keep 2R, as they must: their 13 suites give the same bytes. (2) Quotient, remainder, tuple: right. (3) No room: incomplete, no line, by reading; lack of storage was not brought about. (4) max(5, a−b+4): right in evaluator, C text and page.

**No other place with the old price of a short division.** I searched code, tests and pages. Only `DIVMOD.md` still has 2R, for its trial profiles, and E4-h says so.

**What patch 9 brings besides:** 44 new documents and 19 changed ones (17 by the lower price, 2 repaired), `--check` and `--renamed` in the runner, tests for planner, comparers and gate, and a stricter pattern for a limit's message. All of it is named in the author's report, but its statement that runner and comparers already do what the page says is wrong (above).

Nits: the comparers' own pages don't say that a cut line counts; the runner names a stop at the bound on open calls "different" (it fails either way).

## 3. Drawn starts

| Compared | Runs | Different |
|---|---:|---:|
| blind evaluator against the repository's, 24,000 starts | 47,992 | **0** |
| compiled programs against the evaluator, 3,700 starts, 2,154 programs | 7,400 | **0** |

Eight runs weren't judged: they went past the blind evaluator's own limit. Of the 47,992 runs, 27,100 end in a refusal at one of the seven and 3,434 in a stop from outside. The draw notices faults: of ten changed evaluators it saw eight in 400 starts. [Counts](results/drawn.txt)

## 4. The set of 552 documents

**Each run reaches the event that its claim names:** 489 by a script that reads fact and key against a fresh record, 63 refusals by their words, one by one. The control with too little work fails in 465.

| Faults | Seen by the full set | By the small set |
|---|---:|---:|
| my twenty | 20 | 20 |
| 816 changed evaluators that can be seen, of 822 | 815 of 815 | 814 |
| 80 written blind earlier | 79 of 79 | 73 |
| 207 changed compiled sides | 207 | 189 |

So the author's worry was right: the small set notices a little less than the full one, and it is enough for a yes or no, not for finding faults. Two old faults are now the rule itself (decision 4) and left out. Patch 9 had moved the text under 70 others and patch 5 the code under one: I carried them over ([port.py](faults/port.py)). My twenty were pushed before I opened the author's list. Two of them turned out to be close to two of the author's.

I planted no new fault in the C side. The 207 are the evidence there. That no smaller choice shows all 710 keys: NOT RUN. The small set does show all 710.

## 5. Descriptor

24,069 comparisons of its formulas with what the evaluator asked, paid and showed, on 4,557 events: **0 differ**. Each formula changed by one was noticed. The set S equals what really occurs for all operands below 128, but for the 7 that the page names.

## 6. The limit of 8,000,000 digits

**It can be tested.** `a4_limit.py` copies the evaluator's sources, puts 8 in place of 8,000,000 in one line, and links the copy. The real limit isn't touched. 23 cases end as the page orders: remainder, quotient, short division, the other operations, and the order against refusals and stops. Without the check of the remainder it fails, and that was the author's one unnoticed fault. It is `should-11-limit-test.patch`; on Windows NOT RUN.

## 7. INSTALL.md and FREEZE.md

Steps 0 to 9 ran from the page in a fresh clone, all as promised.
- **The table of trees fails after any commit on main**, also one under `contrib` or in the Lean folder. Seen. The two folders `compiler` and `reference/ocaml` keep their names, so the new table uses these. I ran it on a moved main.
- **A new comparer for long runs touches patches 4, 5 and 9.** It should wait until edition 4 is in. A Lean program or a tool under `contrib` touches none.
- INSTALL takes the tip of a branch, not the reviewed commit.
- Seven places have no command or no expected answer, above all the first four tests of step 11 and its table "by hand".
- FREEZE: eleven commits, not ten; row 5 excepts pins that don't exist there; `checks.json` is in no list.
- Step 10 and the freeze script ran with stand-ins for images and record, on the tree with patch 10.

## 8. The list

**Must before the freeze**
1. Patch 10, and a reader for it.
2. INSTALL with the changes of INSTALL-CHANGES.md, parts 1 to 3.
3. On Windows: the first four tests of step 11 end with exit 0; step 10; edition 3's set on both images.
4. The owner's yes to the sentences on judging, and to the source gate's number.

**Should**
1. `should-12-words.patch`: a build that refuses says so; "standard output"; one exception in the table of E4-a that E4-b already has; what DIVISION calls an action is a step; kinds of row named before they are used.
2. `should-11-limit-test.patch`.
3. FREEZE's nits. Commands for the rows "by hand".

**May**
1. E4-g: a build that lacks a row exits with neither 0 nor 2. Today only "not 0".
2. E4-e: name time, number of events and storage among the limits.
3. "An image asks for them after the WorkHold": "A build may ask".
4. The evaluator says nothing on standard error when storage runs out (exit 4, seen with 30 MB). The page allows it.
5. The other mays of the [list](blind/questions.md).

## NOT RUN

Windows, the pinned compiler, the launcher, `check_pins.py` (on Linux it stops at a tool path), the source gate, lack of storage in an image, development mode on my drawn starts. With gcc in place of the pinned compiler I ran `a4_set.py` (2,208 runs, the numbers of the author), `a4_compared.py` (348 runs) and `a4_ends.py` (51 runs): nothing failed.

Lessons: when a report says "the page only writes down what the tools already do", feed each tool one program that breaks the sentence; three stand-ins of one line each showed three different answers here.
New ideas: (1) install tables name the folders that a patch touches and never the whole tree (every install card); (2) test a limit nobody can reach by one changed constant in a copy (evaluator and runtime limits); (3) keep a blind evaluator written from the page as a standing second reference for each new edition (freeze list); (4) let a bank of faults carry its own port script when a patch moves the text (test tools).
