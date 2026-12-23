# Review of 0382: rules instead of branches
**PASS WITH NITS.** The rewritten programs, their prices and the evaluator agree in everything run here. The advice in WRITER.md is right for the author's examples but too coarse outside them. It should be replaced by the price rule below (corrections.patch).

REF is the reference evaluator, BR the author's branch, X any word (the scripts write no scratch files). All results are SOURCE (run here on Linux, OCaml build of the base) unless marked.

## What one can rely on
- First match, free head tests, paid call before the rules, failure without a matching rule: the page and the evaluator say the same.
- The eight rewritten library definitions keep value and C, also for wrong kinds, and save 1 W for each match. The three rewritten checkers cost 2 W more, or 3 when the catch-all runs.
- Not for: compiled programs, the author's 7,016 and 834 model rows (NOT RUN here), grants too small for both forms.

## Five programs, predicted before running
Predictions by hand from the pages are in EXPECTED.md. The full lists of records are in predictions.json, made by model.py, which I wrote from the pages alone. FROZEN.txt holds the clock time and the hashes. The author's REPORT and scripts were opened after the comparison had run.
Compared fields: every event (kind, site, visit, activation, request, paid or not, balances, step, total paid), every structural line (chosen rule, each rejected head with position, depth, reason and discarded variables), and the projection.

| Program | Outcome | Steps | Paid W,C | Left | Ordinary | Linked-exact |
|---|---|---|---|---|---|---|
| P1 specific head first | ⟨9,a.2(7),5⟩ | 11 | 22,4 | 8,6 | equal | equal |
| P2 general head first | failure g[a.0(⟨⟩)] | 6 | 6,0 | 4,2 | equal | equal |
| P3 two arguments crosswise | ⟨a.0(⟨⟩),5,7,⟨a.1(3),5⟩⟩ | 22 | 72,11 | 28,9 | equal | equal |
| P4 three heads deep, C short | stop, construction | 11 | 13,2 | 3,1 | equal | equal |
| P5 no rule matches | failure m[4,"a.0(5)"] | 7 | 7,0 | 2,0 | equal | equal |

`python3 -B check_five.py REF` repeats it (five.log). Two planted faults (last match instead of first; unmatched call not paid) are each seen.

Beyond the five: 1,200 random programs by rules (321 results, 647 failures, 232 stops) under both observers. First run, together with the cases of the next section: 4 of 2,558 comparisons differed (that log was overwritten). **I was wrong**, not the page or the evaluator. An add or sub refused for work writes null as requested construction unless only one width is possible (EDITION.md, E3-b and E3-e). My frozen model wrote the number. With that rule added in advice.py there are 0 differences. Balances and outcomes never differed.

## The author's numbers, repeated
`python3 -B repeat.py REF BR X` (repeat.log). Programs were taken from the author's captured inputs as data.
- All 68 captured starts give the captured bytes again.
- The library table holds in every entry, valid and wrong kind. So do the site counts of the three checkers. (Wrong-kind column and site counts were read off the captures by a throwaway script.)

| | Author's start, old → new | Own starts | Work saved | Faults |
|---|---|---|---|---|
| frac_magpack | 73,6 → 72,6 | 40 | 1 on 34, 0 on 6 wrong kinds | 0 |
| frac_z_add | 102,7 → 101,7 | 40 | 1 on 33, 0 on 7 | 0 |
| frac_z_cmp | 18,2 → 17,2 | 40 | 1 on 32, 0 on 8 | 0 |
| frac_z_main | 84,9 → 83,9 | 40 | 1 on 26, 11 on 1, 0 on 13 | 0 |
| frac_z_mul | 559,47 → 558,47 | 40 | 1 on 33, 0 on 7 | 0 |
| frac_z_neg | 66,6 → 65,6 | 40 | 1 on 27, 0 on 13 | 0 |
| frac_z_size | 34,2 → 33,2 | 40 | 1 on 28, 0 on 12 | 0 |
| frac_z_sub | 82,8 → 81,8 | 40 | 1 on 33, 0 on 7 | 0 |
| prime | 189,15 → 191,15 | 12 | −2 on 11, −3 on 1 | 0 |
| pell | 5445,433 → 5447,433 | 63 | −2 on 63 | 0 |
| shortest | 3678,222 → 3680,222 | 61 | −2 on 60, −3 on 1 | 0 |

The law checked is: same outcome, same C, saving = matches of rewritten heads, read off the evaluator's own rule-selection lines. The check can fail: its first run counted catch-alls as matches and reported 6 to 13 faults for each definition. That was my reader, not the programs.
Limit: my pell starts all end in truth.0 (rejected). Of the shortest starts 60 do, and one gives none. Only the author's own starts accept there.
The author's 7,016 library rows never ran a catch-all (their own field `fallbacks` is 0 throughout). The wrong-kind claim rested on 8 pairs. The 73 catch-all runs above close that.

## Is the advice right?
The price rule (INFERENCE from the price rows, confirmed by every case below): heads cost nothing. Rules save each read of a tested value on the path. They cost 1 W for the call if there was none, plus every argument read that branches would not have made.
`python3 -B advice.py REF` (advice.log); planted faults in advice-faults.log.

| Attempt to break it | Branches | Rules | Advice in WRITER.md |
|---|---|---|---|
| 40 heads, last one fits, already a call | 5,0 | 4,0 | right |
| tests in the entry, 1 / 2 / 3 / 6 deep | 3 / 4 / 5 / 8 W | 4 / 4 / 4 / 4 W | missing: rules lose at 1, win from 3 |
| computed value, 1 / 2 / 3 / 5 deep | 5 / 6 / 7 / 9 W | 6 / 6 / 6 / 6 W | "branches when computed" is **wrong from 3** |
| two arguments crosswise, one default | 15,0 (18 sites) | 13,0 (10 sites) | right, but the author converts only the outer test |
| whole value a.1(3) used again, rebuilt in the rule | 12,3 | 15,5 | **missing; rules lose** |
| the same with a.1(2^200) | 211,3 | 413,5 | the same |
| the same, value passed twice | 12,3 | 12,3 | a tie |
| tag of the first of 8 tuple fields decides | 7,0 | 53,0 | **missing; rules lose** |
| no field decides | 52,0 | 53,0 | |
| dear argument that this arm does not need | 3,0 | 49,5 | **missing; rules lose** |
| default, value outside the choice | none | the default's value | only hinted at ("wrong kind") |
| no catch-all, value outside the choice | none | failure of the run | said |
| head a.0 on a.0(5) | the arm runs | goes to the next rule | missing here |
| head 28 / 29 constructors deep | 30 / 31 W | 4 W / exit 2, no records | missing: reader limit of 64 open containers |

A tight grant changes the outcome: z_size(zrow.0(5)) with W 8 stops by branches and returns 5 by rules. The author says so.

**A better rewriting.** `python3 -B two_levels.py REF BR X` (two_levels.log) puts both tests of the four two-argument definitions into the heads, with one literal none behind them.

| | Sites old / author / here | Paid W old / author / here |
|---|---|---|
| frac_z_add | 22 / 24 / 17 | 102 / 101 / 100 |
| frac_z_cmp | 16 / 18 / 11 | 18 / 17 / 16 |
| frac_z_mul | 24 / 26 / 19 | 559 / 558 / 557 |
| frac_z_sub | 22 / 24 / 17 | 82 / 81 / 80 |

160 own starts: same outcomes and C; 2 W saved if both signs are cases, 1 if only the second is wrong, 0 if the first is wrong. So rules are shorter here, against the REPORT's remark on written sites.

## Corrections (corrections.patch, `git apply --check` passes; not applied)
1. WRITER.md: the price rule and six cases above; "computed" limited to one tag deep.
2. REPORT.md: the extra sites come from the four-site catch-all, not from rules. It is right only when every tag has a head: with an uncovered tag it runs its else (case 9 of advice.log).
3. native.py: the filter for selections asks for member names that no record has, so `selections` is empty in all 68 rows of NATIVE.jsonl. SELECTIONS.jsonl holds them for 30 starts. The old rows stay as they are.
The delivery's OUTPUT_BINDINGS.json has to be made anew if the patch is taken, or the texts go into an addendum.

## Inputs worth keeping as tests
P2, P4 and P5 of starts.py; the crosswise pair with (5,a.1) and (a.0,5); head a.0 on a.0(5); depth 28 and 29; an add refused for work with two possible widths; z_size at W 8 in both forms.

## NOT RUN
Compiled images. The author's scripts and model rows. Accepting own certificates for pell and shortest. Interruptions (schedule) in ruled calls. Full byte prediction: five programs were compared by the fields named above, not by bytes.

Lessons: count the outcomes by kind before trusting an agreement; 7,016 equal rows never reached the catch-all they were meant to support.
New ideas (PROPOSED): a rewriting tool that moves all nested tests on parameters into heads when no body names the tested parameter; two_levels.py does it for depth two.
