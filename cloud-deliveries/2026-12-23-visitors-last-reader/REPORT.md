# The last reader of the package for visitors

Written 2026-12-23T18:14:42Z, after everything else was pushed. Base: main at 93fdc265e41a1e910689d3c11165d84f41b45463, still the newest main when the patches were made.

| Part | Verdict |
|---|---|
| `VISITORS.patch` as handed over | **RETURN**: a fault in `examples/run.py`, two false sentences, and limits of program 12 that its page doesn't name |
| The same with `CORRECTIONS.patch` | **PASS**. As one patch on main: `JOINED.patch`, SHA-256 e4922c540e6a1ad1279509527628594823f90e28f256e1575096a0f95ce0c298 |
| `BUILD-4.14.patch` | **PASS**, unchanged; `List.find_index` now has a test |
| The viewer's repair as handed over | **RETURN** |
| The viewer with my additions | **PASS** by my own tests: `viewer/VIEWER.patch`, on top of `JOINED.patch` ([VIEWER.md](viewer/VIEWER.md)) |

**For the owner:** [OWNER.md](OWNER.md).

## Still open

1. I wrote the corrections and part of the viewer's repair. Nobody else has read them. The viewer therefore stays outside `JOINED.patch`.
2. No program checks a whole record against its start.
3. The limit of 64 MiB for a record is what ends the larger runs of programs 08 to 13, not their price.

## 1. The shelf, pages 08 to 13

SOURCE. All six programs were read whole, as expressions (`shelf/pp.py`). **No false claim was shown**: 483 tries with a false claim, 1304 in all, each compared with a second way of computing the answer. Logs: `t0810.txt`, `t1113.txt`, `big.txt`. Faults planted in the second ways were noticed.

| Program | What an accepted certificate proves |
|---|---|
| 08 | n is prime: some g with 1 < g < n has order n − 1 modulo n, and every prime factor used has its own tree |
| 09 | the cheapest walk from s to t costs exactly a − b. `run.py`, not the program, compares this with the distance in the question |
| 10 | x, y is the least positive solution, if one grants the theorem on continued fractions |
| 11 | the graph is planar; loops, double edges and points without edges are allowed |
| 12 | the polynomial can't be split over the fractions |
| 13 | d is the least distance; repeated and zero rows are allowed |

A rejected certificate says nothing about the claim, and the pages say so. No claim is larger than what is checked. What was wrong or missing, all corrected:

- **10, false:** "the program then goes through it twice". It doesn't; it takes 2p² + 1 and 2pq.
- **12, missing:** only the primes 2, 3, 5 and 7, only the shifts 0 and 1, and for kind 2 only degrees up to 6. The page said "a whole number s from 0". x² + 11 with the prime 11 is rejected.
- **11, false for a point without edges:** it has no face to list, and the count there isn't 2.
- **09, missing:** the path may have at most n − 1 edges; S and T must be closed under the edges.
- **13, unclear:** the choice of rows is a 1 or a 0 for each row, not a list of row numbers.
- **08, missing:** g lies between 1 and n. Every prime below 300 finishes, but 1009 gives `No answer:`.

## 2. The way of a newcomer

- SOURCE. In an empty Ubuntu 24.04 every printed command works. All links are good. Each row of the table of messages was provoked with a broken start.
- **A fault:** when an allowance runs out inside the subject of a `case_of` or at a call with rules, `examples/run.py` said `No answer:` in place of `Stopped:`. That happened for 322 of 1062 allowances of six small programs, and for none after the correction (`sweep.txt`). The check of the pages now holds one such case, and fails with the old script.
- **RUN.md, false:** "the old record stays". After `Refused before the run:` it is replaced.
- Four causes of a refusal were missing from the table of messages and are added.
- With everything applied to a fresh copy of main: 85 as printed, 0 not; 26 of 26 on the shelf.

## 3. The three sentences that I struck or rewrote

1. "If your file breaks a rule, nothing is run and the old record stays." False.
2. "… tried thousands of true, false and damaged certificates …; no false claim was accepted." A visitor can't see those tests; the page now says that it is only our word.
3. "Models that got an earlier form of this page wrote most small programs right at the first try …" The same.

A hostile but fair reader would quote the front page: "The aim is that others can check a run from its record; today you can check part of it." It is honest, so it stays.

## 4. Private things

SOURCE. No email address, folder of a PC, token or session name in the added lines. The names there are public on main already. One label from the work, `Shelf0408`, became `shelf`.

## 5. The second build script

SOURCE. `find_index` is right, on every list of up to 5 numbers from 0 to 2 and on a long one (`build414/list_test.py`; five planted faults noticed). The earlier report supposed that it serves only the probe build. That is wrong: with older price sets it gives the place in the message "holds itself at /pool/zz/1/2". `build414/reached.py` shows this in the finished evaluator. With a `find_index` that always answers 9, all 13 sets still agree, but this test fails.

## NOT RUN

macOS, Windows, other Linux systems, OCaml 5, Firefox, Safari, a clone from GitHub that has the pages, a language model with the changed page 8. INFERENCE: a certificate of kind 2 and degree 6 is accepted in principle, but every one that was tried ran past the limit for records.

Lessons: sweep every allowance from 0 up to the price of a run, not only the one that is 1 too small; the fault in `run.py` showed in a third of them and in none of the printed examples.

New ideas: PROPOSED (1) let each page of a checker name its limits from a list that is read off the program, since a right certificate that is rejected looks like a fault; (2) a shorter form of record for the shelf, since the length of the record, not the price, limits what can be shown.
