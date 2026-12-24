# Cookbook and peak: report

| | Verdict |
|---|---|
| **A, the cookbook** | **Mend.** All 48 numbers are right. But it teaches a written form that the repository doesn't have, and it was chosen by counting. A page in today's JSON takes its place: ten patterns, ten files that run, a check |
| **B, the peak** | **Take, with one patch more.** The count is right: 12 runs by a count of my own, each step, both ways, 0 differ. The words let a stopped run look finished; patch 06 mends that |
| **second-lines 07, 09, 10, 11** | **Settled by the one list** of third-reader; nothing to fit there. The front page then says that the browser runs both editions |

**PROPOSED: seven patches at the end of the list**, tried on a tree built anew: [INSTALL.md](INSTALL.md), with the owner's two questions. Details: [FINDINGS.md](FINDINGS.md). My own list, pushed before reading: [BEFORE.md](BEFORE.md).

## Still open

1. **The one list doesn't fit main any more.** 9100b7f changed a line of README.md that its patch `a-two-editions` replaces. The fitted patch is in [fit/](fit/a-two-editions.patch); the digests in the list's `plan.json` must follow, or its script will stop (INFERENCE, that script NOT RUN on it).
2. **third-reader's REPORT.md wasn't there** when I finished; its patches were, and I built on them (`4577f84`). By the rule of my task that would mean last-reader's list. The seven apply there as well, with patches 01 to 06 of second-lines first, but there the front page goes on saying "edition 3 only". Only the playground's small runs by hand were tested on that tree.
3. **For the owner:** two questions, in INSTALL.md. The third, whether a caller whose last act is a call still waits, stays open and holds nothing up.
4. **Nobody but me has read patches 06 and 07.**
5. The last changes after the visitors were shown to nobody: one value one name, the pointers to the trap, "reach 3 and 99", construction.
6. Contradictions that the visitor met on older pages, left alone: which edition to begin with (README.md against MODEL.md), and "nothing is proved" (IDEAS.md against PROVED.md).
7. The written form isn't decided. The ten twins in [later/](later/) are ready for the day it is.

**NOT RUN:** Windows, Firefox, Safari, a telephone, a screen reader; the playground's `compare.mjs` (its engine `loom.js` is untouched); the Lean checks, the compiler; the letters other than "all" and "a and n" with the seven patches.

## What was asked

| | Result |
|---|---|
| 1. Before reading | Ten patterns and eleven things a picture must show, pushed first. The names of A's files had shown me its ten; the page says so |
| 2. A as a visitor | Six programs, two of them failed at the first attempt: yes/no is missing, and an option is made but never opened. The second fault was silent |
| 3. A's numbers and form | 48 of 48, record sizes too. It uses the tool before written-form-two's mends; the mended tool gives the same 38 documents |
| 4. Chosen by counting? | Not what a beginner needs: a count finds words, not shapes. Changes, each with its reason, in FINDINGS.md. A reader with only the new page: three of three right at the first attempt |
| 5. B | Read line by line. Keyboard, 320 pixels, dark, light, 400,008 steps: all as it should be. Five faults planted, five noticed |
| 6. second-lines | Above |
| 7. Patches and visitor | Seven patches, each with a test. From the front page a fresh visitor found both. It believed nothing untrue about the peak, but showed me three misleading wordings, mended |

After the seven patches: `check_pages.py` in two parts, 401 and 255 as printed, 0 not; `alive.mjs` against the tool, 0 differ on the shelf's 52 starts, the page's 19 examples and 120 newly drawn programs; faults, 13 of 13 ([results/](results/)).

Pictures: [the patterns](pictures/patterns.png) (not GitHub's look), [the peak](pictures/peak-wide.png), [a stopped run, dark](pictures/peak-stopped-dark.png), [narrow](pictures/peak-narrow.png).

**Who did what.** Three subagents played visitors, two of them with one page only. They are language models, not people. The count, the reading, the pages and the judgements are mine.

Lessons: a recipe page must show how to take apart whatever it shows how to make; else the reader guesses, and in Loom a wrong guess gives none without a word.
New ideas: PROPOSED (1) the playground marks the first step that gives none because of a wrong kind or place (playground); (2) `run` says "this none came from step N" beside the result (tools); (3) after each commit on main, a script tries the waiting list on it, which would have shown open point 1 at once (team's tools); (4) count alive by searching what can be reached as a standing check, since it shares no idea with the two counters (tests).
