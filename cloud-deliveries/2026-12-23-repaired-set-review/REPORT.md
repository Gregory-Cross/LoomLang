# Second review: the repaired test set of edition 3

**RETURN.** Every expected answer is right, but the set still lets a breach of the decided rule for names pass. The corrections are a patch, sealed again: `patch/second.patch` (310 documents).

The exact faults (SOURCE, run):
1. **A breach of the decided rule for names passes.** If the case that `compare` forms takes the name of an equal value of the document, all 288 documents agree. I planted this myself (`1-records/two-gaps/`). The first review returned the set for a fault of this kind.
2. **Ten of my thirty blind faults pass**, five of them in compiled programs. One is plain: after an inner analysis has chosen, a later cut leaves out the outer analysis's cut line.
3. **The README misleads.** It says that standard error beside a record is ignored, but the runner fails it. Its command for `sentences.py` crashes.
4. **`seal.py` seals a descriptor that the page doesn't name**, even a file with the word "hello". It names no changed document or answer.

With the patch, all ten faults, the one on names and 11 of the 12 that the first review left open are noticed. I would freeze with the patched set once the points below are settled.

**Still open**
1. **Owner: the text of the page.** The decided rule must go in, and the set must be sealed again. `4-sealing/trial-2-names.patch` has PROPOSED words. The descriptor states the old rule too (contract 42, 44, 50, 121 and its own `names`). Take out `today` in the same step: otherwise the old evaluator still passes under that word beside the new page.
2. **Owner: about 50 member names and 20 fixed words stand only in the stored records**, not on any page. With the freeze the records define them. PROPOSED: say so in one sentence of E3-e, or add a table (`1-records/SILENT-MEMBERS.md` is a start).
3. **My patch has had no independent review.** What needs reading is short: about 40 new lines of `run.py`, the new `seal.py`, 22 documents. Two programs written from the page already agree with those documents.
4. **No document tests the bound on reserved labels.** It would need about 2.4 MB.
5. **Compiled programs:** 27 documents are NOT RUN. In two refusals (`a-form-of-three-bytes-that-is-too-long`, `reader-no-surrogate`) their reader names a byte one lower than the page fixes, and `compiled.json` stores that.
6. **Windows: NOT RUN**, only read line by line.

## 1. The records of the 125 new documents

- **By program:** `1-records/desk.py`, written from the page, gives all 250 answers. From the page alone it had every ending, count and byte, and 22,668 of 22,668 facts of the runs. After learning member names from the older records, 248 of 250 were equal.
- **The one difference** is `stop-hold-in-a-wrong-kind`, member `primitive.route`. No page names it, so nobody is wrong and the stored value stays.
- **By hand:** ten documents, 1,150 facts for each observer. Three places differed, and each time the hand was wrong: for the result of a call the origin is the call's own Commit (E3-c).
- **A third program:** the stranger's evaluator of part 7 also gives every record of the set.
- **The author's 163 documents** and their records are unchanged; two have other file names.

Limit: all these programs learned the names of silent members from the stored records. They confirm the values, not those names.

## 2. Refusals and reports

57 of the 125 are refused, 11 give a report. The outcome is right by the page in all 68, frozen before the set was opened.
- **For 61, place and reason follow from the page too.** For 7 one of them is only the evaluator's.
- **Three stored reasons mislead:** `there-is-no-reading`, `there-is-no-statement` and `reserved-grounds-have-a-bound`. The new README warns of them.
- **Each document has exactly one error.** With that error repaired, 136 of 136 runs gave what was expected.
- **Where the page is silent or weak:** `2-refusals/TABLE.md`, with a PROPOSED sentence for each. The main one: is a missing `grant` a document error or a report?

## 3. The runner

124 runs of 62 attacks and controls; 112 of the runs are new. No wrong answer to a question that the runner asked got PASS. Eleven runs passed wrongly because of *what* was judged.

| Honest mistakes that passed | After the patch |
|---|---|
| Old names judged under `today` end with the same `PASS` | `PASS, names decided` or `PASS, names today` |
| A damaged `run.py` passes unseen | each run prints its SHA-256; compare it |
| Right only because of a file in the caller's folder | runs in the root folder |
| A library that the program loads is swapped | stays; the README says so |

The deceits that remain, such as a program that reads the set or swaps its own file, can only be found by reading its source.
- **Hangs:** without gcc, or when a compiled program never gets ready, the runner hung. Now it fails with words.
- **What it binds and what not:** table in `3-runner/FINDINGS.md`. The digest of a tree now covers `checks.json` too, which the emitter reads.
- **Portability:** spaces, letters outside ASCII and other working folders work. Other line endings fail, and clearly after the patch.

## 4. Sealing

I had both trials done: a changed price, and the decided names put into the page. Both sets could be sealed and passed. The README alone wasn't enough for it.
- **Yes, a wrong set can be sealed unnoticed:** 30 of 39 planted attempts were sealed, a few of them harmless controls. After the patch 25 still are, but `seal.py` now names what changed.
- **The step that needs a second person** is the change of the expected answers and sentences. That person must work out the new answers from the page before looking. The new README has a list of six steps.
- **A trap:** if the descriptor changes and `checks.json` keeps the old digest, 217 documents fail as compiled programs. `seal.py` now refuses this.

## 5. Thirty faults

20 in the evaluator, 10 in compiled programs, frozen before any list was opened.

| | Already in a list | New |
|---|---|---|
| Noticed by the 288 | 15 | 5 |
| Missed | 0 | 10 |

INFERENCE: the set knows the faults it was built from and misses many others. The thirty aim at combinations, so two in three isn't the rate for an ordinary slip. Thinly tested were numbers beyond 60 bits outside operands, and what an analysis keeps while others run inside it. Each missed fault has a small document in the patch.

## 6. Is each document needed?

1,099 different known faults met all 288 documents; 1,075 are noticed. Of the author's 757 the set sees 745; the other 12 change nothing under the decided names (INFERENCE from the code).
- **Taken away singly**, 244 documents lose a fault its only test, 64 a sentence. 33 lose nothing.
- **The smallest set that keeps all is 258** (247 for the faults alone), proved smallest.
- **PROPOSED: don't cut.** Chosen on half of the faults, a smallest set misses 22 % of the other half, no better than documents drawn by lot. The whole set runs in about two seconds.
- **An order helps more:** `6-size/proposed-lists.json` has a core of 44 and nine groups from easy to hard. It covers the 288 and isn't in the patch.

These counts are for the 288, NOT RUN again for the 310.

## 7. The stranger

**Yes, a stranger can judge an evaluator with this set.** One was written in Go from the page (2,161 lines). Failed documents went from 288 to 140, 35, 4 and 0, and every message named its fault.
- **The best end is exit 3**, since a person must judge the words of refusals. The README says so.
- **Beyond the set** it agreed with the reference evaluator on 28,681 further documents.
- **What was missing:** how to learn the form of a record and how to begin. The README now says both.

## 8. The patch

On commit 6f4992a, from the root of the repository: `git apply` first the first review's `set.patch`, then `second.patch`.

- Seal: `00a005aed1074574402c33cea5d996b0924fb840af548905d5748731014018bc`
- SHA-256 of `run.py`: `fa70ca9da3b41b16f74c294701716c97ecf32907ab4ded31d5b073eadaac6b61`
- SHA-256 of `second.patch`: `43b3fbb562bee6ca825aec0a3c4d7f09c5a29a0c33242ef1b99bd8196e23fab0`

It adds 22 documents (10 for the missed faults, 1 for names, 11 for open refusals), moves three documents to the sentences they test, and changes `run.py`, `cases.py`, `seal.py`, `sentences.py` and the README. The 288 documents and their answers stay as they are.

| Check on the patched set | Outcome |
|---|---|
| Reference evaluator, decided names, plain and renamed; today's names | 3 times PASS, 310 documents |
| Compiled programs, decided names plain and renamed; today's names | 283 ran, 0 failed, 27 NOT RUN |
| The stranger's evaluator, plain and renamed | 0 failed, exit 3 as it must be |
| `desk.py` on the 22 new documents | 18 records equal byte for byte; the refusals and the report agree |
| The 23 faults that the documents are for | 22 noticed; the bound on reserved labels not |
| The runner's own tests | 101 cases, 0 wrong |
| Applied to a fresh copy | equal to what was tested |

Of 20 faults planted in the old `run.py`, its own tests missed 13. After the runner's patch nine are still missed, five of them behind the seal.

**NOT RUN:** the pinned Windows build, Windows at all, Pythons before 3.11, rules in compiled programs, the attacks of part 3 on the 310 documents, a timed human reading.

## How this was done

`EXPECTED.md` was written before the runner and the records were opened, but after the first review's report. I expected PASS WITH NITS; the missed breach of the names changed that. Each part had its own reader and has its own folder with FINDINGS.md. I repeated the decisive checks myself: the breach of names, the 23 faults, the new documents against both programs, and all runs of section 8.

Lessons: when two programs written from the page agree with the stored records, the remaining risk is what no document asks; blind faults find it, and the known lists don't.
New ideas: (PROPOSED) keep the two programs written from the page beside the set and let them check every new record; let them compare grown random documents with the reference before each seal; keep in each sentence row the fault that proves its test.
