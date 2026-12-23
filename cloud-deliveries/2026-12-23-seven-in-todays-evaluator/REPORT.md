# The seven operations in today's reference evaluator

**Done, PROPOSED for review.** Two patches put product, quotient with remainder, `and`, `or`, `xor` and both shifts on main at `f2d9b048`. The joined evaluator builds on Linux with OCaml 4.14.1 and with 5.5.2. It passes the repository's 13 suites, and I found no wrong value, price, name or record.

**The price of `and`, `or`, `xor` is not decided.** It is built as R+1 steps, the review's count. One line holds the choice: `bitwise_steps`, line 3843 of `program.ml` after both patches. The draft's 2(max+1) is `ignore r; 2 * (widest + 1)` there; then the pins must be made again. I built and tried both. In my starts, 292 of 1,160 records depend on it.

**Still open**
- **Review.** Both patches need an independent reader: [FOR-THE-REVIEWER.md](FOR-THE-REVIEWER.md).
- **Owner:** the price above.
- **Owner or the page's author:** a division numbers its values quotient, remainder, tuple. The page puts this order under DECIDED, but the decisions given to me don't state it.
- **The page of dot/0415** needs its prose corrected: four false statements, listed in part 4. Its tables and records are right.
- **Windows:** two image digests in `run.py` stay old until a build on the PC.
- **Source gate:** it passes in changed mode, but the rows that it carries as an open item grow by 561 (part 6).

Statements are INFERENCE from my own runs unless marked. "The evaluator" is main with both patches.

## 1. The patches

They are in `patches/`, to be applied with `patch -p1` in the order `1-bitwise`, `1-pins`, `2-mul-and-divmod`, `2-pins`. Applied to a fresh copy they give the tree that I tested. Corrections 1a and 2a are in them.

- **What had to be made by hand:** two places in the division, where the reviewed patch looked values up by content. Main has no such look-up any more.
- **What I added:** quotient and remainder now have their own place in the account of living values, so a dead one is forgotten, as main does for all others. Three expressions got a fixed order of evaluation.
- **Older profiles: no byte changes.** The 2,069 starts that main keeps give 4,138 equal runs. 36,763 more runs, with exchanged profile names and with the seven names put into older programs, are equal too. 34 of all these runs reached my time limit on every build and are not judged ([results/older-records.txt](results/older-records.txt)).

## 2. Suites and new starts

- All 13 suites (936 runs) equal the digests bound in `run.py`: after each patch, regular and probe, with both compilers ([results/suites.txt](results/suites.txt)).
- **580 new starts** are in `starts/`, with the digest of every record. They cover ordinary numbers, borders, zero, grants one unit short, stops at each boundary, wrong kinds and the build's limit. The final build with 5.5.2 and the probe build give the same records.
- **The limit:** a paid shift to more than 8,000,000 digits ends with exit 4 and one line that says why. Refusals and a stop at `hold` come first. For products I tried it on an image with the limit lowered to 40 digits.

## 3. Values and prices

A subagent wrote [blind/model.py](blind/model.py) from the draft's text and the pages, before it could see a patch or a record. It was told R+1. Its results come from Python's integers.

| Compared | Runs | Differences |
|---|---:|---:|
| every binary operation against the model: price, refusal, digits, holds, balances, value, name | 40,094 (57,490 events) | 0 |
| whole records against `e4.mjs`, the second evaluator, with R+1 set | 40,084 | 0 |

At first there were differences, and all came from two mistakes in my own checker. The checker was then seen to fail with a wrong price, name, value and member.

**Planted faults:** 78, each alone. 72 are noticed by the starts. Of the other six:
- two change nothing;
- one can't arise, since two divisions never have neighbouring payments;
- the limit off by one is seen by `checks/limits.py`;
- two keep dead parts of a division in memory, and **no record shows that**.

## 4. The page of dot/0415

**All 80 records of its 40 starts are equal to the evaluator's, byte for byte.** With the draft's price only 58 would be. A second subagent then sorted the page's 921 sentences and table rows. No table, price, digit range or member is wrong. I checked the main findings myself. In each the evaluator follows the owner's decisions and edition 3's page.

| Place in its EDITION.md | What is wrong |
|---|---|
| line 38 | "A result is formed on every occurrence". A wrong kind forms nothing |
| line 55 | "No price is set by a particular digit". 2·2 costs [56,3] and 3·3 costs [56,4] |
| line 55 | "shifts bound result from width of y alone". The width of x counts too |
| line 5 | CHANGES.md is said to list changed sentences of the evaluator pages. It has none; the draft's list was lost |

Seven unclear sentences, four dead pointers and proposed words for all are in [page/PAGE.md](page/PAGE.md).

## 5. The names of a division

**The order is quotient, remainder, tuple, and it is stable.** SOURCE: the draft (E4-c) and the page of 0415 state it.

| Where | What happens |
|---|---|
| record | 36,580 formed names followed through the runs, 2,954 divisions with three among them: each was the next number |
| stop before the quote or at `hold` | no number is taken |
| stop after `commit` | all three are taken |
| between quotient and remainder | no stop is possible there; both are formed in one step |
| division by zero | only the tuple takes a number |

`names_division.py` has the same order. It can't run on today's main, because the lines that it edits are gone. I ran it on the older state for which it was made: that build gives the same records in 36,600 runs.

## 6. What the source gate needs

I built OCaml 5.5.2 on Linux, so the gate ran for the first time on these patches. Its own self-test passes there too.
- **The patches carry** the moved read and guard sites, the number of probe regions, the digests in `run.py`, and the digest of `run.py` in `stream_reference.py`.
- **Result:** exit 0 for each patch, no row in scope. A planted guard that nobody reads gives exit 1 ([results/source-gate.txt](results/source-gate.txt)).
- **Not solved:** the new comparisons have no guard mark, so the inventory grows from 14,324 to 14,885 rows.
- **Written-order scan:** 41 new rows, all of the mildest class. Main itself has 34.

## NOT RUN

The Windows toolchain, with `run.py build` and `run.py run`; `compiler/check_pins.py`, which stops on Linux already at main; compiled programs; Lean; storage and delivery failures during a division.

## To run again

`checks/build.py REPO OUT --locked [--probe]` makes an image. Then `checks/expected.py IMAGE/evaluator starts/starts.jsonl starts/expected.tsv`, `checks/suites.py REPO IMAGE/evaluator regular`, and `checks/judge.py IMAGE/evaluator blind starts/starts.jsonl`. The other scripts say at their top what they need.

Lessons: a patch that conflicts loudly may still be right only by the old rules. Look for what the new base does to every value (here: forgetting the dead ones), not only for the lines that conflict (`stage_natural`, `Divide`).
New ideas: (1) let the probe build count the values still stored at the end of a run, since no record shows a leak (evaluator); (2) a suite `a4` in `run.py` from `starts/`, once the price is decided (evaluator); (3) OCaml 5.5.2 builds on Linux in a few minutes, so cloud sessions can run the source gate and the written-order scan (tools); (4) a script that finds dead links and missing files in a delivery (tools).
