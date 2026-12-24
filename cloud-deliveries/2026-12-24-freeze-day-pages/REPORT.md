# The pages for the day of the freeze, read

## Verdicts

| Patch | | |
|---|---|---|
| `first-hour` **01-two-editions** | **GO**, with my 03 | All prices, examples, messages and links are right. It cures 7 of 8 false places; 03 cures the last one and the silent ones that a visitor meets |
| `first-hour` **02-your-own** | **NO, take my 04 instead** | `bring.py` works and its allowances suffice. But a page of 89 lines does nearly as much as its some 300, and above about 60 edges neither gets an answer from the normal command. If the owner wants it all the same (`03-equations` and `04-network` build on it): GO with my 02b |
| `compiled-again` **three kept starts** | **GO, as my 05** | Each sees faults that the whole set doesn't, B's and others of mine. `kept.py` itself can't go in: it needs files of its branch |
| `compiled-again` **sentence** | **GO in my wording, 06** | Covered by what was run, but it was silent on one limit: programs with rules that may not fit, such as 07 and 14 of the shelf, can't be compiled yet |

**A's lean, edition 3 first and edition 4 named at once: it holds.** The visitor whose task needed edition 4 took it from line 7 of the front page; the other one stayed with 3. Both were right at the first version.

## The owner decides

1. Edition 3 first on the front page (01). I would say yes.
2. **04 or 02**, never both. My lean: 04. The price of 04: solutions in another program's form must be brought into the file by hand.
3. Whether the sentence on compiled programs appears (06), and that it speaks of a trial build.
4. Who runs `a4_real.py` (05). PROPOSED: whoever changes the runtime, the emitter or the evaluator.

## Order

After row 16 of DAY.md, since 01 links to edition 4's FREEZE.md: `first-hour` 01, then [patches](patches) 03, 04, 05, 06, each with `git apply --index`. 05 stands alone and can go in earlier. 06 needs 03 and 05. With 02 in place of 04: 01, 02, 02b, 03, 05, 06. Messages in `patches/messages.txt`, digests in `patches/SHA256SUMS`.

| My patch | Reason |
|---|---|
| 03-mend-pages | what 01 missed: the browser refuses program 15, the spec folder leads to trial prices, `mul` as a form of its own, records of edition 4, the evaluator's page. And two slips of 01 |
| 04-your-own-page | the page alone, with one example file |
| 05-kept-real | the three starts with a runner that needs nothing else |
| 06-compiled-words | one row of README.md, also in place of "can't be built from a clone", which is too strong |
| 02b-test-command | only with 02: its command and one refusal had no test |

**Rehearsed** in fresh clones ([results/rehearsal.txt](results/rehearsal.txt)): `check_pages.py` 105 as printed, 0 not (with 02: 109, 0; 01 alone: 99, 0); `run.py all` 30 MATCH; `a4_real.py` PASS, 12 runs; `test_bring.py` PASS; 176 links, none dead with a stand-in for FREEZE.md. **One wrong digit planted in a price: 1 not.** No byte under `compiler/m2/editions` changes.

## Still open

1. **`shown` for the wrong map.** Seven of my eight careless files got it, by either way. No program can know the owner's map; both pages say so.
2. **My own lines that nobody has read:** patches 02b to 06. A visitor used the page of 04 and was right; four sentences were mended after that.
3. Two faults that neither the set nor a kept start sees (the site of a position in one byte, the parameters from the ninth on at a jump): whether they can change a record is not known.
4. The 60 starts behind the sentence: I counted B's logs and didn't run them again. New here: 26 starts of the shelf, the three kept ones and a 200-digit prime of my own, all the same on both sides.
5. If the frozen bytes differ from this series, run `a4_real.py` before 06 goes in.
6. Left as they are: `playground/README.md`, `reference/lean/E4/README.md:131`, WHERE-TO-PICK-UP and DESIGN-EXPLAINED ([01-base-walk.md](01-base-walk.md), rows 16, 17, 24, 25, 30 to 32).
7. I had opened A's patches before the walk through the base. So that walk was made by a fresh reader who had not seen them.

**NOT RUN:** Windows and the pinned compiler; the playground in a browser (its code was asked in Node, by a visitor and by the reader of the base); `compiler/check_pins.py`; edition 4's set on the evaluator (its small half was run by the reader of the base); patches 03 and 04 of `first-hour`; people as visitors, all four readers were models.

Details: [01-base-walk.md](01-base-walk.md), [02-pages.md](02-pages.md), [03-compiled.md](03-compiled.md).

Lessons: ask first what stops a tool in practice (here the length of the record, at about 60 edges) before judging what it promises (5,000 lines); and compile the shelf before saying that "real programs" compile, since two of fifteen don't.
New ideas: PROPOSED (1) taking out one statement at a time finds untested lines in under a minute (`tools/lines.py`; all small tools with tests); (2) `run.py` says at `stdout-cap` how to count the record instead (shelf); (3) the message for a program that can't be compiled names the definition whose rules may not fit (compiler).
