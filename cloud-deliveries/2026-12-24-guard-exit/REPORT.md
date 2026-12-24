# The exit at the limit on open calls, edition 4

| | Verdict |
|---|---|
| **The patch of `text-theorem-three`** | **NO GO as it stands, GO for its idea.** The program's change is right. But the page still says "0 for every run that has a projection", which contradicts it, and our own comparer notes an invalid capture for an honest image |
| **The second form of the series** | **GO on Linux**, if the owner says yes and somebody else reads my 45 lines first. Windows is NOT RUN |
| **If the owner says no** | the first form holds as it is. Nothing here touches it |
| **after-the-freeze** | fits both forms. Its `linux-compile.py` calls this limit `DIFFERENT`, which is wrong in both. Two small patches are ready |

## Still open

1. **The owner's yes or no** ([OWNER.md](OWNER.md)). A yes must name the page's new digest, `c6b1611782c09210b44e793c97356f28dcd78823c37bbdcffb5d05c7a8f4f50a`.
2. **Nobody but me has read my lines:** [mend](mend), five short patches, 45 lines more and 14 less.
3. **Windows**, the pinned compiler, the launcher and the rows with a plan: NOT RUN. The whole list is in [CHANGE-OVER.md](CHANGE-OVER.md).
4. **A wrong word that no kept test sees:** if storage or the output fails after the limit's line, the reason must be that failure and not `stack guard`. It is so (checked by `edge.py`), but a later change could break it unnoticed. The exit would still be 3.
5. **Three unclear places of the page, older than this change** ([05](05-page.md)): that `stack guard` stands only at a call; whether the limit or a refusal for work comes first; to what the "one exception" is one.
6. `many-compilers` and my visitor patches touch the same lines: one or the other.

Written 2026-12-24T20:10:01Z. SOURCE, run or read here, unless marked. PROPOSED only, nothing for main.

## In numbers

- Edition 4: 5,842 runs side by side at limits of 1, 2, 3, 5 and 64 calls. In 154 the limit stopped the program: exit 0 became 3, the record stayed. In 5,688 nothing changed, and there exit 0 always came with the evaluator's whole record.
- Edition 3: 1,077 images, all byte for byte the same.
- Eight planted faults, all seen by my checks or a kept test; one of them by no kept test.
- 23 of 23 kept tests with images on both forms; the eight steps of the install page in PowerShell 7.4.
- Three blind readers, ten runs each: 30 of 30 as I had written down before.

| Task | File |
|---|---|
| 1, 2: places and reasons against, pushed before I opened the patch | [01-places.md](01-places.md), [02-against.md](02-against.md) |
| 3, 4: the reading and the runs | [03-reading.md](03-reading.md), [04-tried.md](04-tried.md) |
| 5: the page | [05-page.md](05-page.md) |
| 6: the second form | [series](series), [INSTALL.md](INSTALL.md), [DAY.md](DAY.md), [FREEZE.md](FREEZE.md), [CHANGE-OVER.md](CHANGE-OVER.md), [change-over.patch](change-over.patch) |
| 7: visitors | [07-visitors.md](07-visitors.md), [visitor](visitor) |
| 8: the owner's page | [OWNER.md](OWNER.md) |

My first list had one place that wasn't needed (`a1_sparse.py`: it reads `child.c`, which doesn't change) and lacked `a4_ends.py`, where the new kept tests belong.

Lessons: a check that lets *every* later request for storage fail never sees a program that recovers and ends well, so my first version missed a planted fault; let each request also fail alone (checks/edge.py).
New ideas: PROPOSED · ask "does exit 0 always come with the evaluator's whole record?" as a check of its own over all documents and small limits, since it needs no list of endings (compiler/m2/development, from checks/both.py) · put the page's endings into one table, kind of ending by exit, words and verdict, as all three blind readers asked (edition 5, or a page beside edition 4) · give each blind reader the old wording too, since only that showed which doubts were new (reviews of pages)
