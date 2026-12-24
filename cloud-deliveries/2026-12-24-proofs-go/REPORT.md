**Go: way A can go in as it is.** Its own lines are right but for one wrong count and one wrong title; no page claims more than its theorem, and the build from nothing passes on today's `main`.

**Still open**
1. [words.patch](words.patch), on top of way A: two lines, neither about what is proved. It can go in with way A or later (tree of `reference/lean` then `397b7ccdd8a812e6b242e3630d81df72c75b811c`; without it `9a097877a6a7333cc687ba4905455cb18baa3cf2`).
2. The check can be fooled by a proof file in five ways. Today's files use none of them. [guard.patch](guard.patch) closes four and **needs a reader who isn't me**; the fifth stays open (section 4).
3. NOT RUN: Windows itself; the build of each single commit; the five sentences in `public/` (not part of this task).

Written 2026-12-24T10:52:39Z. SOURCE, run here, unless marked. Lean 4.34.0.

## 1. The author's own lines

166 of 7,194 lines are in no forerunner. Each has a verdict in [READING.md](READING.md). Wrong are:

- **README, program 07:** "there is no fourth ending", after the page has named four: a result, a failure, a refusal, an interruption. The theorem has three cases because it takes result and failure as one. Now "no other ending".
- **check.py, a fault's title:** "the price of 07 forgets the call where no rule fits". The fault asks 1 work too much. The fault itself is good.

The two new theorems on 07, `price_numbers` and `otherwise`, are right, and together they cover every input.

## 2. Left out

No page names a theorem that is gone. One theorem said something that nothing else says: `main_bad`, that program 10 gives `truth.0(⟨⟩)` on every input of another shape. The README lists this as not proved, so it is right. `Ending.lean` was a tool; what it said about 07 is in `whole`.

## 3. The pages as a stranger

| Program | What the folder says is proved | The theorem |
|---|---|---|
| 06 | yes exactly if n = 2q, on any input; the price on two naturals | the same |
| 07 | ending and price on any input | the same |
| 08 | yes means prime, on any input; a right certificate gets a yes | the same |
| 09 | the three yes answers, on inputs of the documented form | the same |
| 10 | yes means the least solution, on inputs of the documented form | the same |
| 11 | a rotation system with Euler's count, on any input | the same |
| 13 | d is the least distance, on any input | the same |

**A drawing without crossings is nowhere called proved.** The README says four times that it isn't, the list of theorems once in bold, and the commit message of 11 too. No commit message says too much.

## 4. Can a proof file fool the check?

Yes. I tried five ways ([tools/attacks.py](tools/attacks.py), [log](logs/attacks.txt)); all five stay green.

| Way | With guard.patch |
|---|---|
| the reader of the shelf's files lies in the proof folder and mends a wrong program | closed: the reader moves into `checks/` |
| an instance gives ∣ another meaning, so "prime" says nothing | noticed |
| a proof file makes Lean skip the audit's examples | noticed |
| a string hides the word `implemented_by`, and another program is run than proved about | noticed |
| a notation gives ∣ another meaning | **open** ([log](logs/guard-notation.txt)) |

Today's bytes: no instance but three size functions that Lean makes itself, no replaced code, no elaborator, and only tactics and one notation, `T⟦i⟧`, which the audit doesn't use ([log](logs/own-lean.txt)). I read the reader of the shelf's files: it favours no program.

With both patches the check passes. With guard.patch 41 of 41 faults are noticed ([log](logs/guard-faults.txt)); after that run I only reworded a comment in the audit.

## 5. Build

- From nothing, one thread, on `8ba9ad83`: passed in 4 min 14 s, with other work beside it. 1,724 theorems, only Lean's three axioms, 46 files read again by the kernel ([log](logs/fresh.txt)).
- Faults: 38 of 38 noticed, once each, run in three parts ([log](logs/faults38.txt)).
- `core.autocrlf=true`: the same bytes, tree and commit messages. The repository's `.gitattributes` turns the conversion off.

Lessons: a pinned statement is only as firm as the signs in it; an instance or a notation in the proofs can change what the pin says.
New ideas: PROPOSED · state the pins in a file that imports only ../E3 and the definitions, compile it before the proofs, and compare the finished statements: that would close the notation too (reference/lean/E3-shelf/checks) · `main_bad` could come back as a second theorem on program 10 (reference/lean/E3-shelf/Shelf/Pell).
