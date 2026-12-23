# Review of 0240 - the next sizes of the first program

**Verdict: PASS WITH NITS.** Every measured number for t = 4, 6, 8 was recounted by an own evaluator and agrees (272 comparisons, 0 differences, including the t=10 checks below). One forecast formula is wrong by N = 945 paid events (finding 1). The t=10 run the report calls NOT RUN is cheap and was done here. The report's own word PARTIAL is honest, but the delivered part is worth using.

## 1. What was done
SOURCE: PROGRAM-INPUT.md; E3/EDITION.md E3-a to E3-e; evaluator pages; the six starts; the 0178 delivery (git show).
Own scripts, none imports the author's: check_start.py (document check, flattening), meter.cpp (evaluator with the E3-b prices), compare.py (own matchings, matrix, rank, formulas, field-by-field comparison), refrows.py. Commands: COMMANDS.md. Output: compare.out, reference.out.
EXPECTED.md was written after the hand-off and the programs, but before the report.

Planted faults seen to fail: price of get, contribution of a case, price of add (work totals differ); self tail call opening a frame (17 frames at t=4 instead of 5); subject released late (reference peak 198 instead of 192); equality read as greater (the program does not end, stopped by the time limit); four document faults (shared site, uncovered analysis, analysis under compare, forbidden member), each refused.

## 2. Counts (all recounted, all agree)
| t, body | paid | W | C | rank | frames | blocks | cells | references | most on one block | record rows |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 4 fold | 2,365 | 6,430 | 743 | 2 | 5 | 129 | 296 | 192 | 28 | 3,128 |
| 4 eight | 2,302 | 6,333 | 728 | 2 | 5 | 129 | 294 | 188 | 28 | 3,055 |
| 6 fold | 36,192 | 74,186 | 8,688 | 4 | 5 | 1,120 | 2,803 | 1,703 | 233 | 47,417 |
| 6 eight | 30,452 | 65,030 | 7,008 | 4 | 5 | 1,100 | 2,747 | 1,687 | 233 | 40,921 |
| 8 fold | 2,161,985 | 3,697,635 | 500,145 | 8 | 5 | 41,963 | 105,343 | 63,395 | 14,357 | 2,817,351 |
| 8 eight | 1,554,338 | 2,720,152 | 315,525 | 8 | 16 | 41,763 | 104,845 | 63,247 | 14,357 | 2,130,627 |

| Other number of the report | Result |
|---|---|
| Step and phase of each peak; phase totals; totals by event kind; calls per definition | OK, all six |
| Surrogate bytes 132,301,880 and 99,329,726, longest line 59, table per kind | OK |
| Milestones (7, 19, 26 per body): step, W, C, SHA-256 | OK, all |
| Matchings 3, 15, 105; both axes in the stated order; whole tables | OK, 11,259 entries per body, 22,518 in all |
| Savings 607,647 / 977,483 / 184,620; 28.1 / 26.4 / 36.9 % | OK |
| Input digests (21) and output digests | OK |
| A, X, L and ones of the elimination path | OK |

The peaks are those of the report's own model (a fresh block for each formation; an owner for each held value and each slot). My model was written from its prose, after reading the author's code too: it confirms the count, not that the model fits the runtime.

## 3. Mathematics (own enumeration, t = 4, 6, 8, 10)
- Matchings (t-1)!! = 3, 15, 105, 945. Entry 1 iff the two matchings together form one cycle through all t points: agrees entry by entry with the table the program builds, also at t=10.
- Rank over the field with two elements = 2^(t/2-1) = 2, 4, 8, and 16 at t=10. The report calls 16 an uncertified expectation; it is now computed for t=10. The general statement is not proved here.
- 6 / 120 / 5,040 = (t-1)! are the ones in the WHOLE table, as the report says ("per arm" means per body). One row has (t-2)!! = 2, 8, 48, 384 ones. "Row counts of ones 6/120/5040" would be wrong.

## 4. The forecasts
| Formula (FORECAST.md) | t=4,6,8 | t=10, now run |
|---|---|---|
| pairing phase paid | OK | 154,149, OK |
| clock 10k-6 | OK | 44, OK |
| hops H | OK | 3,274,425, OK |
| packed matrix paid, W, C | OK | does not apply (table stops at 8 points) |
| fallback matrix, fixed part 27N^2+30N+2 | not reached | WRONG by N: must be 31N |
| fallback interval 161,368,202..691,825,052 | - | the true 419,056,472 lies inside; right ends 161,369,147..691,825,997 |
| rank paid and C from A, X, L, ones (both bodies) | OK | OK with A=878,913, X=6,384, L=5,617,248, ones=2,667,032 |
| rank bracket 30,021,830..13,941,917,645 | - | holds: 200,982,317 (fold) |
| rank scenarios 1.04 and 3.82 thousand million | - | 5 and 19 times too high |
| total scenario 1.20-4.51 thousand million paid | - | misses the true 0.62 |
| about 8.5 million cells | - | 8,360,655, good |
| 121 frames for eight | 16 at t=8 | 121, OK |

**t=10, measured here** (each body about ten seconds; start = H8 with v10 added to the pool):
| body | paid | W | C | rank | frames | blocks / cells / references |
|---|--:|--:|--:|--:|--:|---|
| fold | 620,193,024 | 2,107,884,781 | 153,771,526 | 16 | 5 | 3,345,236 / 8,360,655 / 5,015,425 |
| eight | 528,158,382 | 1,959,667,189 | 125,685,286 | 16 | 121 | 3,343,386 / 8,356,032 / 5,014,041 |

The t=10 paid totals follow twice: from the run, and phase by phase from the formulas with 31N and the exact lookup cost. Its W and C in the matrix phase and its peaks rest on my evaluator alone.
The question "which phase dominates at t=10" is answered: the matrix (68 % of fold's paid events, 83 % of its work), not the rank. One hour needs about 172,000 paid events a second, not 333,000-1,253,000.
**Depth 121 is right**: main, eliminate, then floor(944/8)+1 = 119 frames of xorrows (944 is a multiple of 8, so one more call meets the empty list). The compiler's limit is 64 (compiler/m2/machine/a1_emit.py:24, provisional), so eight cannot run compiled at t=10; fold can as far as frames go.

## 5. Are the program documents valid?
- Under E3-a: yes by my check. Members, names, scope, tree shape, arity, choices, full coverage, one final LF, 8 open containers, no analysis under compare, add or get, no call argument that is an analysis. 520 sites (fold), 803 (eight).
- Under PROGRAM-INPUT.md as installed: **no**. That page defines `a3a-pair` only (lines 114-124); the starts say `a3b-pair`. The reference, built here, refuses H4 with exit 2: "unknown site form at /program/definitions/restore/sites/s0004/0". It refuses the edition's own mixed/MixB.json too, so this is a missing profile, not a fault of these documents.
- With a scratch patch of the reference (reference-a3b.diff: profile name, its rows, owner bookkeeping for an analysis) all four starts H4 and H6 run to exit 0 at their exact grants, with results 2 and 4, the same paid, W and C in total and per event kind, and record rows = the table above plus one projection line. With one unit less of W or of C each stops on that axis. So the exact-grant replay, NOT RUN in the report, holds for t=4 and 6. This is evidence from a patched evaluator, not from the reference.
- Real record bytes there: H4 fold 8,551,581, eight 8,360,842; H6 fold 123,052,484, eight 119,274,446; longest line 7,758 to 12,470 bytes. The surrogate (at most 59 bytes a line) is no guide to size.
- H8 (eight) through the patched reference: NOT RUN TO THE END. Stopped by hand after more than twelve minutes, because it is only extra evidence; it gave no result and nothing here rests on it.

## 6. Findings
1. FORECAST.md:26 and phase_counts.py (matrix_fallback_paid_range): 30N must be 31N. Premise checked: each matrix row costs 33 fixed events with the packed table; the fallback selects its item with one get instead of two, 2 events fewer, hence 31. Confirmed by the t=10 run: 23N^2 + 31N + 2 + 19H + 336,273,525 (exact cost of the mate lookups, t10_matrix_paid.py) = 419,056,472; with 30N the sum is 945 short. Smallest repair: 31N and the two interval ends. No measured number changes.
2. REPORT.md section 1, "PROGRAM-INPUT.md 114-138 gives E3 domain": those lines give a3a-pair, under which every case analysis is refused. Repair: say so and name E3-a as the only page for a3b-pair.
3. All six different starts carry batch/start DOT0178/matchings-rank-clock, so they share one purchase key; the descriptor digest is an old label (ca2db4e9..., today's descriptor is e72c0d21...). The report admits "historical paper context placeholders". Before any purchase: own start names, current digest.
4. A t=10 start needs `v10` in the pool (it holds 0..8). FORECAST.md does not say it.
5. FORECAST.md's scenarios are marked as no estimate, yet the true total lies outside them. Replace them by section 4.

## 7. Quotes
| Reference in the report | Result |
|---|---|
| EDITION.md 3, 9-15, 19-47, 49-55, 59, 65-71 | OK |
| PROGRAM-INPUT.md 114-138 | WRONG in scope (finding 2) |
| ANALYSIS.md 7-27 | OK |
| a1.h 27-47, 50-63, 72-81 | OK |
| a1_runtime.c 118-148, 661-715, 823-824, 982-1003 | OK (661-715 is the walk that counts holders at close) |
| calls.py 768-769; arms.py 284-314; a1_records.c 550 | OK |
| 0178 REPORT 3-21, 31-43; build_ht.py 38-77, 79-117, 119-150; RANK-ALTERNATIVES 17-19 | OK |
| 0178 byte total 635,131,652 | OK (its TABLES.md:57) |
| the "technical review" with eight's t=8 totals | NOT CHECKED, not in the repository; the totals themselves are right |

## 8. Use now
- The compiler lane: H4 and H6 as value, price and frame tests for a3b-pair, after finding 3; expected totals, phases and milestones as listed. H8 as the larger test (fold 5 frames, eight 16).
- The six compare tables give a stage-by-stage check that a rank alone does not.
- Not to be used: the peaks as claims about the runtime, the surrogate bytes, the scenarios.

## 9. Not checked
H8 through the patched reference (not run to the end); linked-exact observer; runtime peaks, native time and memory; exact record bytes against an installed a3b image; the general rank theorem; t=12.

## 10. Ideas (PROPOSED)
- At t=10 the matrix dominates only because `encode` holds eight positions. With ten positions, the literals v8 and v9 and the threshold at 10, the packed formula gives 62,245,262 paid instead of 419,056,472, a larger gain than any change of the XOR body. The eight/fold choice should wait for that.
- A body with bounded depth and most of eight's saving: take eight cells per activation but push them on the accumulator and jump, keeping `restore`. Not costed here.
- The scratch patch shows how little separates the reference from running a3b-pair on programs without ruled definitions; worth a proper card.

**Lesson.** "Not executed" was treated as a question of forecasting, although a direct evaluator in C++ settles t=10 in ten seconds. Before writing brackets for the next size, estimate the cost of running it.
