# The limit on what is alive: five branches, one page

**Verdicts**

- **There is one page now: [PAGE.md](PAGE.md)**, with three places marked for the owner. The frozen evaluator with my patches agrees with a second evaluator, written from the page, on 7,830 drawn runs and 125,631 checks. No difference.
- **What a call counts while it is open: alive-limit is right, the design's proposal isn't.** One cell, and one for each thing that it keeps while it waits. The design charges 23 for a program that reads one name, because of a branch it doesn't take. Its one good reason, to bound a compiled stack, doesn't hold today: with the design's number at 4 throughout, the compiled frame grows from 256 to 3,808 bytes.
- **I found one error in that rule's page.** The number isn't fixed by the place of the call where one site serves both operands. The new page and the patch have it right.
- **The branches differ on a second question that alive-limit doesn't mention:** does a name let go at the end of its scope or at its last read? 193 against 129 in the smallest example. My lean is the end of its scope, as edition 3 does it.
- **PAGE-R1: the numbers can be applied in one way for the ten programs, the record can't.** Five places change a number for other programs. All are closed.
- **Storage is bounded by L only if the result is printed as a list, each part once.** 18 doublings: 126 MB of text and 775 MB of memory today, 7,718 bytes and at most 13 MB as a list. Names of formed values don't belong in it, or equal results would look different.
- **Compiled programs are bounded today by their caps, not by L.** BOUND.md says what must change.

**Still open**

1. **For the owner:** the three questions in [OWNER.md](OWNER.md): what an open call counts, how long a name holds, the result as a list.
2. The register still calls it open whether the limit comes in the same edition as the seven operations. The task says that this is decided: after them. It needs its row.
3. Page and patches have had no independent review. The wording that I changed after the second blind reading has had no fresh reader.
4. The patches on top of the seven operations: four small conflicts, and two places in the division that would be wrong without an error (WAY.md). That merge is NOT BUILT.
5. The pins of `run.py` and the site tables don't fit the patched files yet, so `run.py build` will stop there.
6. NOT RUN: the probe image, the source gate, `check_pins.py`, the pinned Windows tools, Lean, the last-read rule in an evaluator image (only in my own evaluator), storage failures, alive-limit's patch on a shared operand (read only).

**The parts**

| Part | File | In one line |
|---|---|---|
| 1 | [TEN.md](TEN.md), [TEN-CHECK.md](TEN-CHECK.md) | ten programs, committed before any branch was opened. No number was wrong |
| 2, 3 | [DIFFERENCES.md](DIFFERENCES.md) | eight questions. Five differ, two of them only the owner can decide, three are for the team |
| 4 | [PAGE-R1-READ.md](PAGE-R1-READ.md), [PAGE.md](PAGE.md) | the reading of the old page, and the new one |
| 5 | [BOUND.md](BOUND.md) | the bound with its proof, printing, compiled programs |
| 6 | [OWNER.md](OWNER.md) | three questions |
| 7 | [WAY.md](WAY.md) | build on live-memory-both-rules, patch 1, carried over to frozen edition 3; what is thrown away |
| – | `patches/`, [tools/](tools/README.md) | two patches on d2a6cc4, the checks and [their results](tools/results.txt) |

**Evidence** (INFERENCE, my own runs on Linux with OCaml 4.14.1)

- 11 faults planted in the evaluator, all seen by the comparison. One in the list of blocks, seen.
- 1,616 planned stops, each repeated with L = `largest_alive`: all the same.
- The 13 older suites keep their bytes with both patches, and so do 1,800 drawn runs of edition 3's profiles.
- 1,500 drawn programs: the new rule never asks more than the design's at any check.
- Subagents did the two blind readings and the measurements of compiled programs. I checked the readings against my evaluator. The compiled measurements I took over without repeating them.
- A sixth branch, live-memory-review-and-merge, reviews one of the five and joins it with the seven operations. The task doesn't name it; I used it for part 7.

Lessons: a number that "belongs to the text" should be tested on a text where one place is run twice; that broke here, and it is where earlier drafts had broken before (`tools/differ.py`, `s+s`).
New ideas: PROPOSED · let the last line of a record show values and open calls at the moment of the largest amount, so that people see which of the two they need (records); print results of the older editions as a list too, in the viewer only (playground); tell each new session the names of all branches on its subject, since a sixth one was nearly missed here (task cards).
