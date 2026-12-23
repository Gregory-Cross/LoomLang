PASS WITH NITS (proposed). Every number checked is right: all 40 starts replay at every site. But the 28.5% saving is measured against a poor multiplication; against a good one in E3 it is 13.7%, and 0.6% without the Pell program.

Review of 0365, "what the language made you do". This replaces my first version, written before the seven source deliveries were at hand. Letters: W work, C construction, E paid events. D = `dot-deliveries/2026-12-23-DOT-0365-WHAT-THE-LANGUAGE-MADE-YOU-DO/`. Statements are SOURCE (read or run here) unless marked.

## Faults, by weight

**1. The saving of `mul` is mostly a saving on the written ladder.** Places: `D/ADDITIONS.md` item 1, `D/DESIGNER-PAGES.md` page 1, `D/REWRITES.md`.
Smallest example: 1·1 costs 290 W in the ladder and 42 W with `mul`. A test for the factors 0 and 1 answers it in E3 for 54 W, or for 28 W if the caller knows that both factors are numbers. 259 of the 462 products have a factor 0 or 1. I wrote better multiplications in E3 and ran all 40 starts with them (`variants.py`; results unchanged):

| Multiplication | Whole panel, W | `mul` then saves | Without 0353 |
|---|---:|---:|---:|
| The ledger's | 731,802 | 208,258 = 28.5% | 7.3% |
| A: test for 0 and 1, then the old ladder | 671,721 | 148,177 = 22.1% | 1.2% |
| B: A, and the ladder stops one step earlier | 632,052 | 108,508 = 17.2% | 0.9% |
| D: B, lowest bit without a pair, factors 2 and 3 by adding | 606,589 | 83,045 = 13.7% | 0.6% |
| `mul`, price of the draft E4 | 523,544 | – | – |

D is the cheapest I found that also keeps the answer none for factors that are no numbers; I do not claim it is the best possible. If callers guarantee numbers, D costs 601,490 W, and without 0353 `mul` then saves nothing (−91 W).

**2. The first rank and the saving come from one program.** Places: `D/REPORT.md`, "Main conclusion"; `D/ADDITIONS.md`, ranking.
0353 (Pell) has 201,688 of the 289,078 arithmetic W (70%) and 173,116 of the 208,258 W saved (83%). Without it, comparison wrappers lead with 144,621 W to 87,390. The median start saves 2.85%. 19 of 40 starts multiply nothing, and 0346, 0348 and 0359 have no arithmetic W. Leaving out any other single program keeps the order of the named buckets.

**3. Two large detours are missing, and E3 does not force either.**
- *Equal arms written several times:* 4,170 of the 11,954 written sites (35%). A test for equality writes the same arm for "less" and "greater". Smallest example: `mul` in 0353, `mul.s0`, arms 0 and 2; the definition has 103 sites. E3 has `else` for this. With it, all 40 starts give the same result, W, C and E. `D/READER-COMPARISON.md` sees the repetition and asks for new notation.
- *0/1 answers compared with 1 again:* 1,799 events, 44,975 W, 6.1% of the panel. Smallest example: 0360 `f_prime`, `compare(f_bridge(…), one)`. Answering `truth.0` or `truth.1` and analysing that saves all of it. I made this change in all graphs: same results (1 becomes `truth.1`). Without 0353 this is worth more than `mul`.

**4. "No dynamic savings" for comparison notation is false as described.** Place: `D/ADDITIONS.md` item 2.
Written in place, `eq(a,b)` drops the call and two reads, 3 W. Over 0346, 0348 and 0359 that is 11,322 W, 1.5% of the panel, while written sites grow from 3,045 to 3,777. The bucket's size misleads: 132,510 of its 149,245 W are the row `compare` itself, which stays.

**5. Two rows are priced too low.** Place: table in `D/DETOURS.md`.
- *Analysis barrier, 216 W:* only the bodies. Each bridge is also called for 1 W, so it costs 432 W. The author's own repair of 0354 shows 2 W a bridge (35 bridges, 70 W). `nextIndex` in 0359 adds 192 W.
- *Recursion, 1,218 W:* calls only. A loop form could drop up to 8,782 W, 1.2% of the panel: 1,647 for the calls and 7,135 for reading unchanged parameters again.

**6. "Shape validations" is not only shapes.** At least 15,128 of its 68,359 W (22%) belong elsewhere:
- 6,700 W are mathematics: 0346 `ids` (identity and inverse laws), `distinct`, `distinctPrior`; 0360 `f_prime`; 0361 `frac_solvevalid`, which solves the equations.
- 8,428 W are list access and conversion: 0360 `f_len`, `f_top`, `f_natpoly`.

The other way, 21,803 W of `eq`/`lt`/`le` called by shape definitions in 0346, 0348 and 0359 sit in the comparison bucket. So the W of items 2 and 3 overlap and must not be added.

**7. Named fields (item 4) concern a small part of their bucket.** Of the 24,102 W of leftover `get`, 15,642 are lookups at computed positions such as `G[i][j]`, and 8,460 read a fixed field.

**8. Small points.** 0346 `identity` is never called. "0348 edges" does not exist (`edgesValid`, `edgesForward`, `edgesFinite`). `frac_eachwalk` is in the 0361 library but in none of the 11 graphs. 2,156 of the 3,368 written arithmetic sites are four packagings of one library, as the delivery says.

## Other gaps in the ledger

- No "and": guard chains are nests of analyses, each with its own arm for refusal (72 such analyses in 0346, 70 in 0348).
- No negative numbers: 0348 writes weights as pairs; 0354, 0360 and 0361 carry a sign with an offset. Integers are not weighed as an addition.
- Division has no counterfactual, though the draft E4 has `divmod`.
- Some detours are the writer's: vertices counted from 1 (23 written `… − 1` in 0348), or `mode` tested again in the innermost loop of 0346.

## What was checked

| Check | Result |
|---|---|
| Inputs (`inputs.txt`) | 497 of 595 bound files present, all equal. The seven commits are the bound ones |
| Graphs | All 11 equal the public programs; site kinds and self calls equal `STATIC.json` |
| Own evaluator, written from E3-b | 40 of 40 starts equal the ledger's W, C and E at every site, d=61 and d=199 included. With `sub` 1 W too dear, 34 fail |
| Reference evaluator, built here | 40 of 40 equal at every site |
| Products | All 462: operands, old price and `mul` price equal the author's sums per start. `mul` has one price in DESIGN §15.12 and the draft E4 |
| Totals, buckets, static counts, own recount | All equal. One W added to one site makes 5 checks fail |
| Variants of fault 1 | Same answers as the ledger's `mul` on 664 pairs, 48 of them with a factor that is no number. The reference evaluator agrees on 19 of 19 starts each. A planted `add` for `sub` is caught |
| Refusals | The logs show 3 (0354) and 7 (0359), as the ledger says. I ran both first versions on the panel's inputs: 6 of 6 and 6 of 6 refused by the same rule |

**Sample.** Rule from the first round: in each graph, definitions by name, every third from the first. That gives 105 of 301, all opened (`sample.txt`). All are where the ledger says, and each paid site is counted once. Four are in the wrong bucket: `distinctPrior`, `f_prime`, `f_natpoly`, `frac_solvevalid`. Two have no cost: `identity`, `frac_err`. "Forced" holds for the ladder, the division, the sign carriers and the recursion. It does not hold for comparison wrappers, nor for `f_bridge` around a 0/1 test: E3 can analyse the comparison directly.

Written sites, W and E are kept apart in the delivery. The saving of item 1 removes only bodies and calls and adds the new price; I found no double count in it.

## What can be relied on

- All totals, the seven bucket sums under the author's rules, and 462 products with their prices.
- `mul` saves much where both factors are wide: Pell d=199 falls from 79,998 W with D to 40,722.
- Not: 28.5% as an expected gain; "the highest cost is arithmetic" as a general statement; the ranks as an order of benefit. INFERENCE: for programs like the other six, better use of E3 brings more than any of the five additions.

## Not checked

Commit 53f1845667a9 is not here. It binds 98 files of delivery 0302 (building the tools on Linux). The report calls them context; only the unmetered last row of the ledger cites them, and no number depends on them.
NOT RUN: the author's scripts; `mul` in an evaluator (its price is computed); cuts and interruptions; compiled programs.

## Correction and replay

PROPOSED: `corrections.patch` (4 files, faults 1 to 6 and 8) passes `git apply --check` in a scratch copy. Applied to a delivery it needs a new `-R1` folder and new output hashes.

~~~
python3 extract.py SRC WORK                    # WORK beside SRC
python3 find_inputs.py SRC SRC365 REPO
python3 recount.py D [--plant]
python3 replay.py WORK SRC365 [--plant]        # also writes products.tsv
python3 refrun.py | forced.py | panelwide.py WORK SRC365       # need WORK/ref/evaluator
python3 variants.py WORK SRC365 [--ref]
python3 sample.py WORK SRC365 [--show];  python3 view.py PROGRAM.json [definition …]
~~~
SRC holds the unpacked branch 0365, SRC365 the seven source branches. The evaluator was built from the staged files of `playground/test/build_reference.py` with OCaml 4.14 and `-open Shim` (`shim.ml`).

## Added by the lead reviewer
- The saving of 208,258 W and 20,834 C follows from the operands of the 462 products and my own price of `mul` (`lead_check.py`).
- Commit 53f1845667a9 is the public branch dot/0302. I fetched it: all 98 files bound to it are there with the bound hashes. So all 595 bound files are now checked, and the first paragraph under "Not checked" is settled.
