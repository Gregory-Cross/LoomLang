# Long lists and tables: report

Made from commit `4f07c55` on 2026-12-23. Nothing here is adopted, and no existing file was changed. For the owner, in plain words: [OWNER.md](OWNER.md).

## Verdicts

1. **Three of the four programs need nothing.** SOURCE (runs): building and adding up, reversing and sorting grow like n or n·log n in edition 3. Only a table that keeps changing is bad as a list: 16 to 18 times the work for 4 times the places.
2. **Edition 3 can cure even that.** A tree of pairs brings the table to n·log n: 422,224 work in place of 5,816,977 at n = 256. It is ready for the shelf as program 14.
3. **Of five designs I chose `put`,** a tuple with one member changed, or one more at the end, as a new value: [PUT.md](PUT.md). It brings the same table to 73,631 work, and its record from 455 to 34 MB. One change and one read together cost 47 instead of 1,337 work. It is worse than pairs for merely building.
4. **The hard point has an answer.** A price of about 3·bits(i+1) cells covers what a build has to do, whoever holds the old tuple. It never asks about sharing. No rule that asks only for the operands can also be fair to a build that overwrites when it is alone: DESIGNS.md shows it with two programs.
5. **My advice: don't put `put` into an edition yet.** What stops a certificate of a hundred thousand numbers first is the bound of 100,000 input values and the record, about 64 KB for each number listed and added up. The case against is in [AGAINST.md](AGAINST.md), and I find its reasons 1 and 3 decisive for now.

## Still open

- **Lean: NOT RUN.** The network settings of this session refuse the download of the toolchain. `lean/BuildList.lean` was never seen by Lean and may not compile. Only its prices were checked, against 44 runs.
- **Compiled programs: NOT RUN.** What PUT.md asks of a build was played through in Python with counted steps, not compiled. What a `get` loses in speed when a tuple may be a tree is unknown.
- **The probe image of the patched evaluator: NOT RUN.** `run.py` binds the sources by digest, and its tables of read sites belong to the old text. Whoever takes `put.patch` must renew SOURCE_LOCK, REGULAR_SOURCES, PROBE_SOURCES, READ_REGIONS and `program-sites.json`. I built with `work/build.py`, which leaves the locks aside.
- **linked-exact with `put`** was not compared; the 5,000 programs ran under ordinary only. Lines between the events were not compared either.
- **Nobody but me has reviewed** the page, the patch or program 14.
- Owner decisions, when the next edition is planned: whether `put` goes in; whether the bound of 100,000 stays.

## The parts

| Part | Where | Standing |
|---|---|---|
| 1 what the pages say | [FOUND.md](FOUND.md) | done; every quotation is looked up by `work/found.py` |
| 2 measurements | [TABLES.md](TABLES.md) | done; records at three sizes, prices up to n = 4,096 |
| 3 without a change | `patches/shelf.patch`, `work/programs.py` | done: program 14, with README |
| 4, 5 designs, the hard point | [DESIGNS.md](DESIGNS.md) | done |
| 6 the page | [PUT.md](PUT.md) | done |
| 7 patch, second evaluator, faults | `patches/put.patch`, `work/second.py`, `data/` | done, but for the open points above |
| 8 before and after | [TABLES.md](TABLES.md), end | done |
| 9 Lean | `lean/BuildList.lean` | written, NOT RUN |
| 10 against, and for the owner | [AGAINST.md](AGAINST.md), [OWNER.md](OWNER.md) | done |

## What was run

SOURCE, unless marked.

- **Older tests, on the patched evaluator.** The 13 suites (936 runs) and the 434 documents of edition 3 under both observers, plain and renamed: all PASS, so the same bytes. `data/older-tests.txt`.
- **5,000 drawn programs.** Each ran with a large grant. If it finished, it ran again at its price, with one work less and with one construction less. That made 17,909 runs, and none differs between the two evaluators. Compared are every priced event (price, balances, name of the value), all of E3-h that is special to a line of `put`, and the ending. Counts by kind are in `data/compare-*-half.txt`. In the first half alone 7,913 puts inside, 4,094 at the end, 6,421 outside, 20,446 of a wrong kind, 814 refused for work, 287 for construction, 100 stopped by the host.
- **The second evaluator.** A subagent wrote it. It was given PUT.md, the page of edition 3 and three pages for beginners, and was told to open nothing else. It asked 10 questions about PUT.md and had read all of them as I meant; three led to clearer words (X1-h).
- **Ten planted faults,** one at a time in the patched evaluator, on 250 programs each: all noticed, and nothing differs without a fault. `data/faults.txt`. The worst, writing into a tuple that is still held, showed at first in only 4 of 871 runs. So I made a quarter of the programs keep and show old versions; now it shows in 53 of 870. The numbers above are from after that change.
- **Is the price enough?** `work/honest.py` keeps tuples as trees and counts: 300 random histories of 400 steps, half of them from old versions. Cells made never exceed the construction, steps never exceed the work. With the planted fault "always copy" the steps reach 12.75 times the work and the check fails. It also found an error of mine in PUT.md X1-g.
- **Program 14.** `examples/run.py all` on a clean clone with the patch: 28 lines, 28 MATCH. Its expected answers were worked out in Python before the evaluator ran; its prices were taken from the run. A position outside the table is answered with `option.0(⟨⟩)` (one trial). `compiler/check_pins.py` ends INCOMPLETE here, for want of the Windows tools.

To repeat: apply `put.patch` in a copy, then `python3 work/build.py COPY OUT`, and in `work/` `python3 compare.py OUT/evaluator second.py 0 5000` (about four minutes).

## Findings on the way

- **A cheap test for zero.** `get(⟨option.1(⟨⟩)⟩, i)` is `option.1` exactly for i = 0 and `none` otherwise. With its two reads it costs 4 + bits(i) work and no construction. A `compare` with zero costs more than 20 work, and 2 construction. The shelf's loops could use it.
- **Calls that wait make long records.** Every line lists all open frames, so recursion of depth d writes lines of length d. The tree whose calls wait costs 12 % less work than the one whose calls don't, but writes a longer record (455 against 424 MB at n = 256).
- **Blocks and two-list queues.** INFERENCE, NOT RUN: blocks of √n places cost about √n steps for a change, so the tree wins from a few hundred places on. A queue of two lists is linear in all and needs no change of the language; it doesn't help a table.
- **Constants as a map.** If the program holds the way to each place as a constant, a change and a read cost 440 work in place of 1,337. The bound of 100,000 ends this before 4,096 places, where the start was refused.

## 9 · What a proof looks like

INFERENCE, since nothing ran. `lean/BuildList.lean` proves its loop with the lemma `loop` of `Programs/Loop.lean`, in four steps: the environment that turn j finds (n − j, and the list built so far); one turn, from the rules for get, sub, tuple and case; the last stay; and the list so far as an equation about lists, by induction. The result is `correct`: for every n the program returns 1, …, n at exactly `price n`. The loop itself needs no induction in the proof.

For `put` one would add to `reference/lean/E3`: three rows in `Price`, a `putEvent` on three operands beside `getEvent`, a form in `Program`, and the rule `computes_put`. Because the price is a function of the operands, all of this has the shape that is there. Under rule 3 of DESIGNS.md, counting holders, it would not. Two theorems need care: `held_cost_paid` counts each held value as if it stood alone, which is false for tuples that share their parts, so it must count the nodes of the tree. And a refusal now has a construction that is found after the work, as for Add.

Lessons: a comparison that finds no difference says little until a planted fault shows how often the drawn programs can see it; the worst fault here was nearly invisible until old versions were kept and shown.
New ideas: write the start context once instead of in every line, which would save about a fifth of each record (19 to 20 % measured, for the record format of a later edition); use the zero test by `get` in the shelf's programs; before any table design, decide the bound of 100,000 input values.
