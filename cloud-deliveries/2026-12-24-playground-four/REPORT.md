# The browser playground with edition 4, read

## Verdicts

| | |
|---|---|
| **Can it go in on the day after the freeze?** | **GO, with my patches 1 to 4,** once somebody has read those (some 700 lines, tests included). Not as delivered |
| `01-engine` | **GO with my 1.** Every answer, price, name and shown step agrees with the reference evaluator, except at limits of its own: there it gives up before a refusal that is due, against E4-e, and it ends every run at 100,000 steps |
| `02-ui` | **GO with my 2.** It works in a real browser. But the new operations are explained nowhere, and one sentence of edition 3 had lost its reason |
| `03-pages` | **NO.** It doesn't apply after the freeze-day pages. My 2 and 4 stand in its place |
| Edition 3 stays as it is | **Yes in the engine:** 1,482 runs on old and new code, none different. On the page as delivered 134 of 1,344 runs looked different, with my patches 2, one message improved on purpose |
| Begin with edition 4? | **My lean: yes,** for a visitor's own programs |

## The owner decides

1. **Should the front page send new visitors to edition 4?** I would say yes: old programs cost the same there, and a product and a division are what people try first. Patch 5 does it. Without it, patch 4 only corrects what becomes false. Reasons: [04-front-page.md](04-front-page.md).
2. **How long may a run of edition 4 be on the page?** The delivery said 100,000 steps, without a reason. I propose 1,000,000 steps (some 500 MB in the browser) or 1 GB of values, whichever comes first.
3. **Should edition 3 get the same limit?** Today a run without end fills the memory until the tab dies. I left it, since edition 3 was to stay as it is.

## Order

After the freeze and the freeze-day pages (`first-hour` 01, `freeze-day-pages` 03 to 06): the delivery's `01-engine` and `02-ui`, then [patches](patches) 1, 2, 3, 4, and 5 only after a yes. Each with `git apply --index`; messages in `patches/messages.txt`, digests in `patches/SHA256SUMS`. Rehearsed in a fresh clone by `checks/rehearse.sh`: all apply, `check_pages.py` 105 as printed, 0 not.

## What was run

| | |
|---|---|
| Against the reference, built here, 13 suites as recorded | edition 4's whole set 1,686 runs, edition 3's 1,344, second set 138, 2,000 drawn programs 4,000: **no difference**, delivered or mended |
| At the page's limits | 11 starts: 8 different as delivered, 0 mended |
| The playground's own test, with a new part for edition 4 | all agree; new `edition4.mjs`, by hand and without the reference |
| Planted faults | 11, eight in shortcuts, all noticed |
| Browser | Chromium 159, from the disk: both editions, long runs, wrong documents; [pictures](pictures) |
| Longest silence | some 3 seconds in a run, 8 while loading a document of nearly 8 MB |
| Visitors | two fresh subagents, one before and one after my patches |

Details: [01-forecast.md](01-forecast.md) (written before the patches were opened), [02-engine.md](02-engine.md), [03-browser.md](03-browser.md), [04-front-page.md](04-front-page.md).

## Still open

1. **Nobody but me has read patches 1 to 5.** The last sentences, changed after the second visitor, no visitor has seen.
2. The page doesn't explain where "working space" in a price comes from. Both visitors asked.
3. Older than edition 4 and left alone: a stop and a broken document have the same red bar; "Your own document." replaces the explanation as soon as an example is edited; a negative number gets no word of its own.
4. If the frozen bytes of edition 4 differ from this series, run `compare.mjs` and `edition4.mjs` again.
5. `playground/test/results.txt` is still the output from before edition 4; the README says so.
6. In the comparison of the page for edition 3, steps 0 to 40 and the last were looked at, not those between. The engine was compared on all steps.

**My own slips on the way:** five prices worked out by hand were wrong and the engine right; two planted faults changed no answer and one was replaced; a sentence of mine on the price of a division was false until the second visitor tried 17 by 0.

**NOT RUN:** Firefox, Safari, a telephone (only its width), a screen reader, Windows; the recorded build of the reference (this one is OCaml 4.14.1 on Linux); real visitors; `compiler/check_pins.py`.

Lessons: a second evaluator can agree on every document of a set and still be wrong where it gives up, since no set reaches its limits; set the limit to a thousandth in a copy, and the reference can judge that too (`checks/limits.cjs`).
New ideas: PROPOSED (1) compare the page itself, old against new, view by view (`checks/same-page.cjs`), for every change of the playground: it found a lost half sentence that no engine test sees; (2) E4-e asks each build to name its limits: a list of all builds and their limits in one place (docs); (3) a line in the price that says how the working space is counted (playground, SHEET.md).
