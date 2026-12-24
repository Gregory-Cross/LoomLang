# Review of edition 4: the evaluator and its judges

| Patch (`edition-four-whole`, `9080ce65`) | Verdict |
|---|---|
| `order/1-evaluator` | **PASS** |
| `order/2-without-L` (evaluator) | **RETURN**: it changes records of an older profile. One line; [mend/1](mend/1-older-division.patch) |
| `order/3-shift-zero` (evaluator and judges) | **PASS** |
| `patches/4-judges`, with the runner `run.py` of `patches/2` | **RETURN**: some wrong records are called "no answer". [mend/2](mend/2-after-the-stop.patch). The gate and the long rows in it: no finding |
| `last/1-points` | **PASS WITH NITS**: words below |

**Still open**
1. The mends are mine, so somebody else must review them. They go on top of `order/3`, in order.
2. **The newer series `edition-four-last` (`51e52c94`) has finding 1 unchanged and part of findings 2 to 4.** `mend/1` applies there as it is, after its seven patches; then [mend/last-series/2-and-3](mend/last-series/2-and-3.patch) in place of 2 and 3. Finding 4a isn't mended there; its words are `BROKE` in mend/2. Seen on `without-L`; `with-L` NOT RUN.
3. The owner's yes to the source gate's number, which will be **near 2,800, not near 561** (below).
4. Everything in [WINDOWS.md](WINDOWS.md): NOT RUN.

## Findings

**1 · must · `order/2`, `B8.price`.** `L` was taken out for every profile, not for a4 alone. So 38 of the 102 runs of the older suite `b8` lose `"L":N`, and `linux-quickstart.py suites` stops there. The PC would have stopped at `--suite b8` too. `last/2-without-L` has the same line. The author's REPORT counts only the 137 records of a4. SOURCE: [older-starts.txt](results/older-starts.txt): base against `order/1` 0 of 1,804 runs differ, against `order/3` 38, with mend/1 0.

    let common = ("K",i k)::(if Option.is_none zero_mark then ["L",i low] else [])@common in

**2 · must · all three judges, after a program's own stop (E4-e).** The page wants the lines after the stop to be exactly those of a stop at `hold`. The judges look at a few members only. Right lines, a right stop and then rubbish without a line feed, a wrong cause or a member too many: `a1_compare` and `stream_compare` said "no answer" in 10 of 10 runs, the runner in 4 of 10 (due: difference). Such a run never passes, but a wrong record is put down to lack of room. The kept tests hid it: their own made-up end of a stopped run lacks two members that the page demands. With mend/2 all bytes are compared. What it expects equals the evaluator's own lines at 2,443 stops, both observers.

**3 · must · `a1_compare`.** (a) `stack guard` at an event that isn't a call is "no answer"; the other two judges say difference, as the page does. (b) Exit 0 and the own stop cut inside its line is "difference"; the page says no answer. Both in mend/2.

**4 · should · exit 2 and its words.** (a) `Fatal error: exception Out_of_memory` with exit 2, where a refusal is due, is a **match** for the runner. OCaml and Go end so by themselves. The set's README admits it; mend/2 makes it incomplete. (b) One line feed on standard error counts as a word in `stream_compare` alone. Mended.

**5 · should · kept tests with holes.** [mend/3](mend/3-kept-tests.patch) closes three; each new test was seen to fail with its fault planted.

**Nits for `last/1-points`.** In MEMBERS, `primitive`, for "keep their route at a stop at `hold`": "keep their route at a stop at `hold` that the schedule ordered. In a program's own stop (E4-e) it is `unreached`." Without it our own programs are wrong by the page at `add` and `sub`. `edition-four-last` already has such words, so nothing is left to do if that series goes in.

**Not a finding against this patch.** A stop ordered by the start is a match on the page; `stream_compare` calls it incomplete, `a1_compare` can't make such a row ("ending of a later edition"). Both are so on main for edition 3.

## Evaluator

Function by function: [REVIEW.md](REVIEW.md). Frozen first: [freeze](freeze).

| Own run | Result |
|---|---|
| 2,000 starts, both observers, against `second/zero`; prices, results and ends against my own table | 4,000 runs, 0 differences. Every row of table E4-b, refusals of both kinds, 497 planned stops. The second evaluator still writes `L`; I took that one word out of my copy |
| The 13 older suites, 434 documents of edition 3 | 1,804 runs; only finding 1 |
| The sets of E4 and E3 | 1,128 of 1,128; PASS |
| No unpaid work | seven operations on 30,000 digits, refused as fast as reading alone |
| Memory | 13.7 MB after 500, 2,000 and 8,000 rounds; a control that keeps its pairs grows |
| The limit of digits, planned stops, refusals | right in 7 cases |

## Judges: 220 made-up runs, ten for each cell

| No | Written | Ended | Due | As delivered | With mend/2 |
|---|---|---|---|---|---|
| 1 | the record | 0 | match | right | right |
| 2 | the record | not 0 | no answer | right | right |
| 3 | a beginning or nothing | 0 | difference | right | right |
| 4 | a beginning, cut anywhere | not 0 | no answer | right | right |
| 5 | nothing | 2, says refused | difference | right | right |
| 6 | nothing | 2, silent | no answer | `stream_compare` wrong at white space | right |
| 7 | nothing | other | no answer | right | right |
| 8 | other bytes, or more | any | difference | right | right |
| 9 | own stop, whole | any | no answer | right (at `add`, `sub` in our programs' form) | right |
| 10 | own stop, cut | any | no answer | `a1_compare` wrong: finding 3b | right |
| 11 | own stop with a fault | any | difference | wrong: findings 2, 3a | right |
| 12 | an ordered stop with the word of the build | 0 | match | runner right, see above | the same |
| 13-17 | where a refusal is due | all | as frozen | right, but finding 4a | runner right; `a1_compare` still calls a crash with words a difference, which no image of ours writes |

Row 18 (missing or changed files) is asked of the runner by its own check and of the gate below; the comparers' receipts are made up from the kept tests' stand-ins, so the real launcher is NOT RUN. Lists: [as delivered](results/judges-as-delivered.txt), [mended](results/judges-mended.txt).

## Gate

New: suites `E4-A4` and `E4-A4-LONG`, profile `a4-pair`, seven words in a program, record version P2-3. Bound: the start, the offer and the record by digest; the row by the table in the tree; the image by the plan and by the manifest's start, profile and mode. **The evaluator is not bound by the gate**: only a long row names it, and only the comparer looks. 90 starts of the set, with the compiler's own records: 67 released, 23 withheld for a known reason, and **none of 20 kinds of change got through** ([gate.txt](results/gate.txt)). One byte of the start changed: withheld, "other bytes than the row's source"; with the row changed too, "not in the table"; with table and manifest too, "no Match". An image of edition 3 for a row of edition 4: withheld three times, last by the record even if its manifest lies. The image itself was a stand-in.

## Faults: 34 of my own (15 in the evaluator, 19 in the judges and the gate)

| Not seen by any kept test | What then |
|---|---|
| the limit of digits is gone for a short division, for a quotient, for a remainder (3) | **open**: a start for it needs hours here. PROPOSED: a twin of the evaluator with a small `digits_bound` |
| the limit comes before a planned stop at `hold` | mend/3 |
| `account capacity` is no known limit in `a1_compare` | mend/3 |
| the gate takes a row whose stream isn't the table's | mend/3 |
| a product takes room for ab digits before it is paid | no output can show it. `checks/unpaid.py` shows time, not room |
| two divisions share the number of a body; a range written over a gap | harmless with today's code (INFERENCE) |

The other 25 are seen ([evaluator](results/evaluator-faults.txt), [judges](results/judge-faults.txt)).

## The source gate

ESTIMATE: I ported its helper to OCaml 5.3.0 in a scratch copy, since 5.5.2 can't be had here ([diff](checks/source-gate-5.3.diff)). Against the faster evaluator, as INSTALL runs it: **2,802 open items, 0 in scope** (2,803 with mend/1). 623 of them are new or reopened, 2,179 are old rows whose text or neighbourhood changed. Counted over the whole evaluator instead: 14,637 rows before, 15,188 after, 551 more; that is the kind of number that the 561 was.

**For the owner, in three sentences.** Each row is a place in the evaluator's text where it chooses between two ways or reads a value, and where no machine has checked that the probe build reports this choice. A row is no fault that was found, only a place that a person still has to look at. Most of these are old places beside changed text, the new ones come from the seven operations, and none is of the kind that must be zero.

By kind the new ones are arms and tests of patterns, comparisons, conditions, and calls that compare ([all lines](results/source-gate.txt)). **Rows behind which a real fault could hide: yes, the limit of digits** (`Bits.grown` and its two calls in `finish_binary`): three planted faults there are seen by nothing. The certificate of `shl`, the far shift and the ends of D have rows too, but the set sees faults there. Finding 1 had no row at all, so the number says nothing about such a fault.

## How far this goes

SOURCE: OCaml 4.14.1 on Linux, regular build. The compiled side, `check_pins.py`, the probe image and PowerShell: NOT RUN. After the mends `compiler` is `2158536` and `reference/ocaml` `6916a0c`, so INSTALL's table of trees needs a new row, and FREEZE the new digest of the set's list. The work wasn't split among other sessions.

PROPOSED: (1) `checks/allold.py` or `linux-quickstart.py suites` after every patch that touches `program.ml`. (2) The gate's receipt also names the digest of the table that it read. (3) A row of `E4-A4` names its evaluator, as a long row does.

Lessons: a kept test that makes its own expected bytes can carry the judge's fault; take them from another program (here the evaluator, stopped by a schedule at that event). Evidence: `checks/after_stop.py`.
New ideas: PROPOSED run the older suites of the evaluator after each optional patch, not only after the series (installs); build twins with small limits so that limits can be tested in a second (evaluator, compiler).
