# Review of 0362: price bounds with a general conditional proof

**Verdict: PASS WITH NITS.** No accepted bound was too low, no false certificate was accepted, and no false line was found in the proof.
The one correction that matters is to the first pages: they say "conditional" without saying on what (`first-page.patch`).

## What can be relied on
- If the reference evaluator admits a start of `a3b-pair`, an accepted certificate (kernel A or B) bounds its W, C, E and, on return, the result width. The upper limits also hold for runs cut by a grant or interrupted. SOURCE for the cases run below, INFERENCE (my reading of the proof) in general.
- It covers **one document**: its input domain is the one offered value with digits forgotten (same shape, same widths). The format has no way to state "every input up to width 8"; the kernels handle such domains correctly (tested by replacing the start domain), but the checkers refuse such a certificate.
- It does not cover: `a3a-pair` (refused), the linked-exact observer (refused), compiled programs, documents the evaluator refuses, or programs answered UNKNOWN.

## Hypotheses: who verifies each
| Hypothesis | Verified by |
|---|---|
| Certificate belongs to these bytes, this entry, ordinary observer | checkers |
| Offered input lies in the certified domain | checkers (they recompute the domain from the document) |
| Profile a3b-pair, descriptor digest string, W and C both present, one offered and admitted handle, no repeated or negative choice declaration | checkers |
| Every reachable call has a row; ranks fall; rows and top follow from the rules | checkers |
| A lower limit above zero needs grant ≥ upper on both axes and no schedule | checkers |
| The document is admitted: tree of sites, unique names and scope, unique pool values, widths and stored counts, B14, legal schedule site, lexical form, no foreign member | **the user** (run the evaluator's reader). `price/dual.py` catches most of it, not string escapes |
| Run follows the edition: no storage, transport, producer or ticket fault; no frame limit | **the user** |
| The kernels' prices and rules are the edition's | nobody formally; read and tested here |

The top of REPORT.md, of HANDOFF.md and of RULE-AND-PROOF.md does not tell a reader this. REPORT.md names admission only in passing ("not to executable admission", "NOT RUN"); none of the three says at the top that a checker answers `CONDITIONAL` for a document that isn't a start at all.

## Form by form
Read against EDITION.md E3-b to E3-e. "Steps" counts model steps in the 5,000-program campaign; the model equals the evaluator on every start compared. "Upper met" = programs-with-domain reaching the form whose W upper (kernel A) is attained by some input. Last column: planted price or rule faults whose bound an evaluator run breaks, of those planted; – means none was planted there.

| Form | Edition line, as the proof cites it | Proof true? | Kernel A / B | Steps | Upper met | Faults caught |
|---|---|---|---|---:|---|---|
| entry (once, not again in calls) | L50 | yes | right / right | 792,549 | 7241 of 8063 | A 1/1, B 1/1 |
| literal | L43 | yes | right / right | 2,919,713 | 6114 of 6857 | A 1/1, B 1/1 |
| local | L44 | yes | right / right | 2,781,443 | 5695 of 6517 | A 1/1, B 1/1 |
| let | L42 | yes | right / right | 541,082 | 2574 of 2948 | A 1/1, B – |
| tuple, all | L51 | yes | right / right | 528,973 | 2729 of 3048 | A 2/2, B 2/2 |
| – empty tuple (1,1) | L51 | yes | right / right | 85,263 | 593 of 659 | – |
| – repeated fields all charged | L51 | yes | right / right | 528,973 | 2729 of 3048 | A 1/1, B – |
| case formation | L31 | yes | right / right | 306,735 | 1957 of 2185 | A 2/2, B 2/2 |
| add, incl. 2^k−1 | L27 | yes | right / right | 341,377 | 1855 of 2193 | A 3/3, B 2/2 |
| sub, incl. zero result | L48 | yes | right / right | 465,655 | 1613 of 2307 | A 4/4, B 2/2 |
| compare, same width | L34–35 | yes | right / right | 111,592 | 841 of 1279 | A 4/4, B 3/3 |
| compare, different width | L34–35 | yes | right / right | 240,954 | 954 of 1344 | A 1/1, B 1/1 |
| add, sub, compare: wrong kind | L28,36,49 | yes | right / right | 621,957 | 3287 of 3950 | A 1/1, B 1/1 |
| length of a tuple (j=0: C 1) | L40 | yes | right / right | 316,307 | 1908 of 2145 | A 2/2, B 2/2 |
| length, wrong kind | L41 | yes | right / right | 74,965 | 520 of 608 | A 1/1, B 1/1 |
| get inside | L37–39 | yes | right / right | 113,775 | 636 of 756 | A 2/2, B 1/1 |
| get outside | L37–39 | yes | right / right | 174,655 | 1167 of 1324 | A 2/2, B 2/2 |
| get, wrong kind, width of the index counts | L39 | yes | right / right | 102,702 | 764 of 879 | A 1/1, B 1/1 |
| analysis: mapped branch | L33,73 | yes | right / right | 123,177 | 823 of 1194 | – |
| analysis: else | L33,73 | yes | right / right | 148,189 | 253 of 518 | – |
| analysis: outside subject gives none, else skipped | L33,73 | yes | right / right | 387,113 | 2200 of 2492 | A 1/1, B – |
| call, arguments in order | L30,47 | yes | right / right | 789,919 | 2927 of 3410 | A 1/1, B 1/1 |
| call with a bare none argument | L69 | yes | right / right | 68,765 | 457 of 519 | – |
| repeated primitive child | induction measure | yes | right / right | 310,291 | 1707 of 1992 | – |
| rules: patterns, first match | L45–47,75 | yes | right / right | 251,736 | 1745 of 1906 | A 2/2, B 1/1 |
| rules: unmatched, also at depth | L46 | yes | right / right | 97,760 | 1005 of 1044 | A 1/1, B 1/1 |
| unmatched passes through field, payload, argument, operand, initializer, subject | L29,46 | yes | right / right | 160,811 | 1319 of 1374 | A 4/4, B 1/1 |
| self call and jump | L77 | yes | right / right | 228,574 | 685 of 937 | – |
| interruption, three boundaries | L128–130 | yes | right / right | 5,000 | – | A 1/1, B 1/1 |
| W cut, incl. add/sub with unknown size | L55–57 | yes | right / right | 5,572 | – | – |
| C cut | L55–57 | yes | right / right | 3,976 | – | A 1/1, B 1/1 |

a3b-pair only: both checkers refuse a3a-pair, whose 22 shared rows cost the same. A choice of count zero (unused, or analysed with no branch) is declared in every campaign document and sometimes analysed; both kernels treat it correctly. Width b(0)=1 is in every width test.

Monotonicity statements (proof, "Local rules"): add and sub work nondecreasing in each width, sub's result antitone in the second operand, compare handled by equality of widths and not as monotone. All true. `rows.py` recomputed the true extremes for all 29,241 pairs of intervals inside 0..17 and 6,000 wide pairs, for each operation: all sound in both kernels. Add and sub are exact in both. Compare is exact in B; A's upper W is loose in 12,661 of 35,241 pairs and its lower W in 6,108. Wrong-kind, get and length rows are exact in every one of the cases tried.

## Evidence (SOURCE, all on this machine)
- Own generator (`gen.py`): 6,700 programs (5,000 main, 500 for the fault corpus, 900 with failure on part of the domain, 300 with a moving `get` index), every one certified by both arms. 13,196 certificates also passed the other checker; 204 of B's were refused by A only because A wants its own exact box.
- Points of a certified domain: 941,542. Offered domains tried whole 5,197, climbed with a limit of 240 tries 1,503. Domains widened over width steps and shapes: 4,078 certified, 32 UNKNOWN.
- Evaluator runs: 41,918, equal to my model in status, W, C and E each time (MODEL DIFFERS 0). Cuts, exact grants, upper−1 and the three interruption points are among them.
- **Bounds broken: 0** (upper or lower, W, C, E, width, and the return and failure boxes of the root row).
- Best actual = upper, main campaign, kernel A / B. Offered domain: W 4575/5000 / 4581/5000, C 3772/4100, E 4974/5000, width 4363/4438. Widened domain: W 2666/3063 / 2682/3063, C 2237/2520, E 3041/3063, width 2641/2708. W stayed under 75 % of the upper in 17 offered and 34 widened domains. Full distribution in `results.json`.
- False certificates (`attack.py`): every number ±1 or 0, bool or float, every part deleted, emptied, doubled or null, in 60 certificates, against both checkers: 0 accepted that were false. B accepted 571 changed price limits, all looser. Equal ranks, endless `f(x)=f(x)`, missing rows, dear branch claimed unreachable, foreign input, program, start, digest or grant, duplicate keys, `true`, `1.0`, `1e0`, NaN: refused by both. 10^400 and 5,000 digits: UNKNOWN. `-0` is read as 0.
- Author's archive (`archive.py`): all 2,200 starts rerun; paid amounts and stream digests equal, recorded bounds reproduced, counts 1,800/63/100/19/18 and 1,809 point boxes confirmed. All 81 output digests match.
- Planted faults (`plant.py`, evaluator runs as the judge): 66 of 67 caught; price faults 41 of 41, covering all 18 paid rows in both kernels (rows that share a line of code share a fault). Two result faults of `get` in A and one in B went unseen in the first 8,000 starts (`rows.py` saw them), so I added the moving-index family, which catches them. Missed: A: rank never checked + own memo; it is harmless, see finding 4.

## Findings
1. **Nit, but fix before anyone quotes a bound.** First pages: see above. `first-page.patch` puts one paragraph below each of the three titles; `git apply --check` passes.
2. **Nit.** `safe_cli.py` calls the bare checkers, which accept documents that aren't starts. Smallest example: add an unused site `"zz":["literal","k0"]` to any program: both answer CONDITIONAL, the evaluator says "unreachable site". Of 11 kinds of refused document, 10 can pass the bare checkers; `dual.py` accepted none of the 11 (300 programs each) and accepted all 300 unchanged ones. PROPOSED: let the command use `dual.py`, and print the bounds: it now prints only the status and condition.
3. **Nit.** The author's panel hardly tests upper limits: 1,809 of 2,000 boxes are single points, both kernels give the same box on all 2,000, and only offered inputs are run, never the rest of the certified domain. The claim holds, but this panel wouldn't show a fault in a monotonicity lemma. My campaign fills that.
4. **Remark.** The rank test in both checkers is not what stops a cycle: rows are replayed in rank order and a child must already be replayed, so removing `T[k][0]>=r` accepts nothing unsound. Harmless; both guards may stay.
5. **Remark.** Kernel B accepts wider price boxes but wants result sets equal; "containment equation" in the proof should say that containment is for prices only.

## Inputs to add to the author's tests
Domains that span a width step (compare with unequal maxima, get with the index range across the arity), calls that fail on part of the domain only inside each composite form and a `get` index that moves across fields (`gen.py`, seeds from 100000 and 200000), grants equal to the upper and one below it, and the refused documents in `dualcheck.py`.

## NOT RUN
The author's campaign, mutant and control scripts (read only). A formal proof of the kernels. Compiled or Windows runs. Full E3 admission. Programs over 4,000 events, documents over 60,000 bytes. Domains over 240 points were climbed, not tried whole (counted as capped). For wide domains the checkers ran with the start domain replaced; as shipped they refuse such a root.

## Commands
`P`=copy of the author's `price/` (with `reader/` beside it), `V`=folder with the evaluator and `loomrun.py`, run in `scripts/`:
`climb.py P V 1000 6000 main.json corpus.pkl`; `climb.py P V 20000 20500 …`; `climb.py P V 100000 100900 …`; `climb.py P V 200000 200300 …`; `rows.py P 17`; `attack.py P V`; `dualcheck.py P V`; `archive.py AUTHOR_DIR V`; `plant.py P V corpus2.pkl,corpus3.pkl plant.json WORK 8000`, and `… corpus4.pkl … 3000 "get "`. `gen.py`: seed below 100000 general, from 100000 and 200000 aimed.
