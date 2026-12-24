# The first hour of a new visitor, on the day after the freeze

## Verdicts

| | Verdict |
|---|---|
| **A**, ten programs from the pages (0607) | **Its runs are right, its trial can't show what it was for.** I ran all 100 starts again: 100 as expected. But the readers were told the profile and handed the pages, and the front page wasn't among them. **Its patches: right in the main, not to be taken as they are.** They say "proposed" and "not frozen", send the reader for prices to a page that has none, and leave out the front page. What is right in them is in mine. |
| **B**, the converter (0610) | **It converts faithfully and never repairs a wrong solution** (6,096 small problems against the definition, none differs). **Not to be taken in this form.** 10 of my 12 files were read as another problem than their owner means, or against the owner's convention, without a word; 5 of these got a yes to a claim that is false for the owner; the way back said MATCH to all ten. Two of its three programs aren't on the shelf, it doubles `examples/run.py`, and its allowance never stops anything. |

**My lean: a new visitor starts with edition 3, and learns in the same breath that edition 4 exists and is one word away.** Programs for 3 run on 4 with the same price, the browser runs only 3, and what hurt the visitors was silence, not edition 3. To be looked at again when the playground runs edition 4. Reasons and the other side: [04-pages.md](04-pages.md).

## Still open

1. **The owner:** the lean above, and whether each of the public pages appears: `01-two-editions` (seven pages and that of program 15) and `02-your-own` (a new page, `bring.py`, its tests).
2. **When:** 01 goes in after row 16 of DAY.md, since the front page links to edition 4's FREEZE.md. Without it the front page calls edition 3 the newest on the day of the freeze.
3. **What waits:** `03-equations` for program 17 of `good-for`, `04-network` for program 18 of `honest-rivals`. If the owner takes other programs or numbers, both need fitting. Matching and flow wait for programs that the shelf doesn't have.
4. **A wrong problem file still gets its `shown`.** No program can know what its owner meant. `bring.py` prints every edge (up to 40) with names; a hurried reader can still pass over it.
5. **My lines that need another reader:** `bring.py` (allowances measured, not proved), the price formulas in SHEET.md, and the last mended sentences of YOUR-OWN.md and MESSAGES.md.
6. **The evaluator says `unknown E3 primitive` under edition 4 too.** The page explains it. To change the message means new images: not proposed for now.
7. **PROPOSED, not done:** a checker for colourings, as the next one.
8. **NOT RUN:** Windows; a browser (I asked the playground's own code, in Node); `compiler/check_pins.py`; the forms of 03 on `proth-and-parity`'s program; people as visitors, all five were models.

## What I did

| Step | Where | In short |
|---|---|---|
| 1 | [01-first-walk.md](01-first-walk.md) | pushed before I opened A: ten false lines, four choices that nobody explains. The freeze as planned changes no page that a visitor reads |
| 2 | [02-visitors.md](02-visitors.md) | two visitors, four harder tasks: all eight last answers right, but three programs needed another version. Both found edition 4 only by looking through folders |
| 3 | [04-pages.md](04-pages.md), [patches/](patches/) | one text. After it a visitor found edition 4 at line 7 of the front page and foretold two prices exactly |
| 4, 5, 6 | [03-converter.md](03-converter.md) | the twelve files, repairs, the allowance and what it should be, which forms to keep |
| 7 | [02-visitors.md](02-visitors.md) | a reader with a map of its own: right at the first try. Its slip got a `shown` too, so the page and `bring.py` changed. A second reader, with a faulty file, said no |

`bring.py` writes an input for `examples/run.py` and has no programs, no runner and no starts of its own. The way back of B lives on in its tests.

## Installing

`git apply --index`, in the order of the numbers; messages in `patches/messages.txt`, digests in `patches/SHA256SUMS`. Rehearsed from these files in fresh clones of the base:

- after 01 and 02: `check_pages.py` 109 as printed, 0 not; with one digit of a price changed, 1 not. `test_bring.py` passes.
- after 01, 02, `good-for` 01 and 02, 03, `honest-rivals` 03 to 05, 04: 151 as printed, 0 not; the shelf 36 MATCH; `test_bring.py` passes ([results/rehearsal.txt](results/rehearsal.txt)).
- Planted faults in `bring.py`: 38 of 39 noticed ([results/planted.txt](results/planted.txt)). The other takes out a refusal that `run.py` makes in the same words.

All links of the pages lead somewhere, but for edition 4's FREEZE.md, which comes with the freeze.

The visitors were subagents, and I ran their programs again; all judgments are mine.

Lessons: a way back that shares the conventions of the way there can only find the program's slips, never the owner's; say in words what was read, item by item, and give a reader a file with a planted slip to see whether that helps (`results/twelve.txt`, 02-visitors.md).
New ideas: PROPOSED (1) give trial readers only the front page and never the profile, with one task that needs what the pages hide (cards for page trials); (2) a refusal test compares the message too: three of mine passed for a wrong reason until a planted fault showed it (all tests of refusals); (3) DAY.md gets a row "pages that speak of the newest edition" after row 16 (freezes); (4) short price formulas on a page get a script that compares them with the evaluator, as `tools/sheet.py` does (SHEET.md).
