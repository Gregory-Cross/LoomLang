# One shelf and one set of proofs for edition 4

**GO, after the freeze.** Twelve patches in [series/](series): four new programs, a second and a third form of program 10, and all their proofs in one folder with one check. Three patches in [owner/](owner) wait for the owner, and the series needs none of them. Order, trees, times: [INSTALL.md](INSTALL.md).

| | On the shelf | What only it shows |
|---|---|---|
| 16 | one power that shows a number to be prime | a certificate of one number, and a price that is a proved formula |
| 17 | equations in 0 and 1 | a proof that there is **no** solution |
| 18 | does a sorting network sort everything | a statement on all inputs, without a certificate |
| 19 | the primes below N | an answer computed, by the sieve from school |

Not on it: the second prime, the second system of equations, the matching, the flow, new forms of 03 and 12 ([why](01-LIST.md)).

**The new proofs for 17 (0609): PASS.** Every right certificate gets its yes, and whatever has no solution has a certificate. I restated all of it in sums and remainders and proved that the two agree. **Its counterexample is right**: on the evaluator the run stops. The earlier formula fails even sooner than 0609 says, from 207 equations on instead of 658. **Its own allowance is right**, and hundreds of times larger than needed ([03-READING.md](03-READING.md)).

**The joiners' own lines: no theorem and no definition is wrong.** A verdict for each group is in the same file.

## The owner decides

1. **The page "What edition 4 is good for"** (`a-page`). One of its three sentences was wrong for 5 wires and is mended. My lean: yes.
2. **The front page of examples/** (`b-front-page`), ordered by what a visitor wants to see. My lean: yes.
3. **Grants up to 10^9 in `run.py`** (`c-larger-grants`). A prime of 100 digits then runs in 11 seconds. My lean: yes.
4. **Is it meant that a literal costs 1 work, whatever its size?** A program for edition 3 with a table of answers counts the primes below 300 for 15 work. Matching rules is free as well. So a price means little unless the size of the program is told with it. This holds for edition 4 too, whose prices aren't frozen.
5. The shelf's page still says of the checkers among programs 08 to 13 that "none is proved". For several that is out of date. The sentence `public/shelf` of `three-proofs-read` mends part of it and still applies.

## Still open

- **0605 (matching) stays unread**, since it isn't taken.
- **Nobody new has read the pages after my last mends**, nor the lines listed below.
- The allowance for 17 lies above what `run.py` takes from 54 equations with 54 unknowns on. The page says so.
- No price is proved for 18 and 19.
- A better sieve for edition 3 is likely (INFERENCE of the rival's author). It would change only prices on page 19, which already says that edition 3 is cheaper.
- `reference/lean/E4/THEOREMS.md` doesn't list 16 to 19 yet; I left it alone because of the freeze.
- NOT RUN: Windows, the browser, the compiler, `compiler/check_pins.py`, the planted faults of the edition 3 folder. The lines that `last-lines-four` marks as its own weren't read here.

## Checks

SOURCE, from a fresh clone of GitHub. The Lean check ran before my last mends on five files of `examples/`; the trees of `reference/` are the same before and after.

| | Result |
|---|---|
| all patches in order, trees compared | as in the list, also with the three for the owner |
| each proof patch by itself | builds, no warning (with kept modules) |
| `run.py all` after 07 to 12 | 34, 36, 38, 40, 44, 44 lines, all `MATCH` |
| `check_pages.py`, with the owner's three | [136 as printed, 0 not](logs/pages.txt); one digit of a price changed: noticed |
| edition 4 folder from nothing, one thread | [passed](logs/fresh-e4.txt): 2,908 theorems, only `propext`, `Classical.choice`, `Quot.sound`; `leanchecker` read 103 files |
| edition 3 folder from nothing, one thread | [passed](logs/fresh-e3.txt), `leanchecker` read 67 files |
| planted faults | [51 of 51 noticed](logs/faults.txt). Those that empty a statement or a definition and still build: three each for 16, 17 and 18, two for 19 |

**Claims.** Each price that is compared stands beside a program of another author, or it went ([04-CLAIMS.md](04-CLAIMS.md)). A subagent wrote two such rivals without seeing the programs. One of them cuts the gain of edition 4 on page 10 from 78 to 70 %, and is on the shelf now.

**Two fresh readers** (subagents, one after the other) understood every yes and every no, and predicted their own examples rightly. To believe a yes they would have to trust: Lean and its statements, that the evaluator follows the written rules, and `run.py`. Between them they listed over twenty points; I mended those that I agreed with. The worst: "several times shorter" at 5 wires, a record "shorter" for every N, and "exactly these inputs get 1" without a word on the allowance.

## What changed when joining

- **The network's proofs moved into the common folder.** Their tool of 380 lines was the common one under another name. It stands once now.
- Every program of edition 4 is the same file, byte for byte, on the shelf and in `data`. The check compares them.
- 17 has the program with the proofs, and the input `110=1` and the rival of `good-for`.
- Left out of 0609: three files that refute a formula which no page contains any more.

## My lines, which need another reader

- `Shelf4/Rows/Plain.lean` (71 lines), and section 17 of `checks/Audit.lean`.
- `checks/check.py`: `NEW`, `SAME`, the list form of a fault, and the faults on 16 to 18 as fitted.
- Page 17, its `find.py`, a check in `one-by-one.py`; the table on page 10; the new paragraphs of the other pages and of the folder's README.
- `edition-3-faster` of program 10, by a subagent: tested by both of us, not proved.

Lessons: a rival written blind by somebody else cut a gain that its author had believed; ask for it before the page is written, and ask a reader for the smallest case of each "shorter" and "cheaper".
New ideas: PROPOSED · tell the size of the program beside every price, since rules and literals are free or nearly so (shelf pages, price list) · let the audit define the words of a theorem anew, from sums and remainders, and prove them equal, in place of unfolding the author's (reference/lean checks) · one `data` folder that the shelf's `run.py` reads directly, so that no file stands twice (examples, reference/lean)
