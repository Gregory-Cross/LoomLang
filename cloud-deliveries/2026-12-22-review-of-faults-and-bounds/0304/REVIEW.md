PASS WITH NITS. Every number I checked is right (all 97,310 cells of the measured matrix come out the same in my own run), but the 52 are fitted to the author's own faults: of my 30 they notice 13.

Unchanged evaluator: the prepared one, whose b14 capture had been reproduced. My faults were frozen before I opened REPORT.md or any fault list (my_faults.py, sha256
57335fdd10041e43...). SOURCE = read or run by me, INFERENCE, PROPOSED as marked.

## Use it for
- Adding tests beside edition 3's own 200 starts. The documents are small (52 files, 37 KB; both observers in about half a second), and the ones I calculated by hand end as the pages demand.
- The matrix, the cover of 184 faults and the lower bound of 52, each for these 185 faults and 263 documents only.

## Correct first
1. **Only 41 of the 52 are new.** The 11 named E3-* are byte for byte files of the edition (mixed, derived, gaps, prices). Beside the edition's own set exactly those 41 are needed for the author's faults (41 faults with pairwise disjoint noticing documents), and no fewer. The report recommends "the 52 beside the original suite" and doesn't say this.
2. **The 52 can't replace the edition's own set.** They miss three of my faults that it notices, two of them wrong prices or deficits: F04 (length of a tuple with 2, 4, 8 positions priced as one position less), F05 (construction deficit lost when both allowances are short), F17 (origin of a bare none as argument lost).
3. **"52 are necessary" sounds stronger than it is.** In 40 of the 52 disjoint faults only one of the 263 documents notices the fault at all, mostly the one written for it. The bound measures how the faults and documents were made, not how many tests the language needs. The report limits it to the matrix, correctly.
4. N38 and N40 select the analysis itself, so under linked-exact they have two grounds and end with exit 2 and no report. Their single-ground report is tested under ordinary only. With selection ["d","entry",1] both observers tests it (run: exit 0 and the same one report).

## Still open
- Ten of my 30 faults are noticed by nothing we have (edition 3's 200, the 52, the repository's program suites): F08 F10 F16 F18 F22 F24 F27 F28 F29 F30. my-documents/ notices all of them.

## 1. My 30 faults
SOURCE: compare.py over 30 evaluators, both observers, stdout, stderr and exit; the unchanged evaluator against a copy of itself gives 0 differences.

| | noticed | by result or price | by the record only | by exit or message only |
|---|---|---|---|---|
| the 52 | 13 of 30 | 7 | 5 | 1 |
| edition 3's own 200 | 12 of 30 | 8 | 4 | 0 |
| both together | 16 of 30 | | | |
| both and 7 of my documents (J1 J2 F24 F27 F28 F29 F30) | 30 of 30 | | | |

Over edition 3's own set the 52 add **four**: F07 F12 F25 F26. Two of these, F12 and F26, are faults the author had also planted.
Coincidence with the author's faults: four are the same fault (F06 F12 F23 F26), fourteen are near one, twelve are neither. Without the four: the 52 notice 9 of 26, the edition's set 10, together 12.
I looked for hard faults as well as plain ones, so these shares are no estimate for faults in general. My own documents were written after I had seen what was missed.

| fault | part | author's | the 52: sort, documents (first) | edition 3's 200 | older suites | mine |
|---|---|---|---|---|---|---|
| F01 | price tuple.form | M132 | result, 2 (0281-P199-F) | result, 4 (Fields-C) | b4 b8 | F21 J1 |
| F02 | price compare | M046 | result, 1 (E3-N6) | result, 6 (DC) | - |  |
| F03 | price sub | M081 | result, 2 (E3-N6) | result, 12 (DC) | - |  |
| F04 | price length | M110-112 | - | result, 4 (Slots-C) | - | F04 J1 |
| F05 | deficits, shared event path | M101 | - | result, 7 (CaseHit-WC) | b4 | F05 |
| F06 | deficits, add and sub | **= M106** | record, 1 (E3-add00-W) | record, 5 (add00-W) | - |  |
| F07 | stop after commit |  | record, 1 (N11-visit2-commit) | - | - |  |
| F08 | stop under hold, compare and wrong kinds | M095 | - | - | - | F08 J2 |
| F09 | linked sample | M160 | result, 1 (N11-visit2-commit) | result, 2 (DC) | - |  |
| F10 | visits, analysis |  | - | - | - | F10 J1 |
| F11 | rule matching | M141 | - | - | a3b b14 | F11 J1 |
| F12 | rule matching, record | **= M151** | record, 1 (N52-nonempty-pattern) | - | a3b |  |
| F13 | rule matching, record | M149 | - | - | a3b b14 | F13 J1 |
| F14 | price add/sub/compare.wrong-kind | M040 | result, 1 (E3-Gap04) | result, 18 (Gap04) | - |  |
| F15 | analysis | M154 | - | - | b6 | F15 J1 |
| F16 | analysis, cuts |  | - | - | - | F16 J2 |
| F17 | evidence, bare none argument |  | - | record, 1 (BareArg) | a3b | F17 J1 |
| F18 | bindings, let | M158 | - | - | - | F18 J1 |
| F19 | names, formed counter |  | record, 2 (E3-N6) | record, 4 (DC) | b4 b8 | F21 J1 |
| F20 | identity, seeding |  | record, 7 (E3-CaseHit-C) | record, 111 (CaseHit-C) | a3b |  |
| F21 | identity, compare |  | - | - | b8 | F21 J1 |
| F22 | evidence, pending frames |  | - | - | - | F22 J1 J2 |
| F23 | get, position test | **= M117** | result, 2 (E3-Gap21) | result, 2 (Gap21) | - |  |
| F24 | admission, roots | M021 | - | - | - | F24 |
| F25 | admission, heads | M033 | result, 1 (N26-duplicate-var) | - | b14 |  |
| F26 | document errors, names | **= M004** | exit, 1 (N16-entry-param) | - | - |  |
| F27 | document errors, live operands |  | - | - | - | F27 |
| F28 | reader, UTF-8 |  | - | - | - | F28 |
| F29 | reader, nesting |  | - | - | - | F29 |
| F30 | admission, walk bounds |  | - | - | - | F30 |

- None of the 30 is equivalent: each one is noticed by some document.
- Smallest cases, all in my-documents/ (my_documents.py writes them): F10 two definitions whose analyses have one site name; F15 a subject of another choice with the same count; F16 a cut inside two open subjects; F21 ⟨compare(2,1), order.2(⟨⟩)⟩, where the second must be found equal to the first; F24 a stored count smaller than the declared one (the author's N35 has another relation); F27 an analysis as operand in a rule after an all-variable head; F30 offered and literal roots with exactly 100,000 visits, which contract 36 counts apart from the reserved ones.
- "older suites" are reference/ocaml/*-program-starts.json (592 observer runs, old_suites.py): they notice F11 F13 F15 F21, which both edition 3's set and the 52 miss.
- Prediction kept as written: I expected 16 to 22 for the 52 and got 13; I hadn't expected them to miss F04, F05, F13 and F17, and F19 is noticed against my guess.

## 2. The author's numbers
- SOURCE: I built the 185 faults again from the three MUTATIONS files with my own builder, and ran the 263 documents: 0 of 97,310 cells differ in "noticed or not". The 52 notice 184 of 185, the edition's 200 notice 130; the survivor is M093.
- SOURCE: cover_check.py: cover 184; the 52 listed detector sets equal those I calculate from the matrix; they are pairwise disjoint. Planted: each of the 52 taken out breaks the cover; a repeated fault and every possible 53rd fault are rejected as part of the disjoint list.
- SOURCE, by hand from E3-b, c, d (work, construction): N01 1+1+1+3 = (6,0), returns 1. N51 get.outside 1+1+1 = 3, total (6,0), none. N33 1+1+(1+bits 3) = (5,2). N43 (1,1)+(3,2)+3 = (7,3), returns 0. N57 1+1+1+1+5 = (9,3), ⟨1,0⟩. N52 (4,0), second rule. N50 add of two zeroes 2+2+16+4 = 24, held and released, paid (3,0). 0281-P261-C the same add with C=0: construction stop after (3,0). N09 stop before the second call after (8,0), sample (1,0) and (7,0). N04 (6,0) and N58 (4,0), sample (1,0) and (3,0). All as the evaluator writes them.
- SOURCE: the 24 documents that never enter (6 names or sites, a call's arity, two subpatterns, single grounds, two with several grounds) are refused with the cause and place that E3-a and the table of E3-d give; N31 and N32 under linked-exact only. Prices of the other E3-* files: not worked out again by hand.

## 3. M093
The edit (staged program.ml:5142) leaves out Core.stop in run_arithmetic, at a work refusal of add or sub on two naturals.
**Decision: without effect on anything a run writes, for every start document, profile and observer; not equivalent inside.** The report's "conditional" is careful but its conditions aren't needed for the output.
- SOURCE, by reading. The one caller is program.ml:5528. Core.stop turns the account from Open to Terminal; the view was opened a few lines before, so it can't raise. From there on: the refusal's record takes the pair before and, for edition 3, a zero outstanding; for older profiles it reads outstanding, which is zero in both states. Then Stopped is raised and nothing opens another view. available, committed, last and publication give the same in both states, and the cut lines and the projection read only those.
- If the record can't be written, latch calls Core.failure_reservation: 0 in both states, and the field it goes to (failed_hold) is never read. finish sets Terminal by Core.abort without looking.
- Grant shortfalls: this is the place itself. Schedule: a stop before the quote comes earlier, hold and commit are never reached. Two holds: none is taken yet. Compare, get, formation and the wrong-kind rows have a Core.stop of their own, which M093 leaves.
- SOURCE, run (m093_wide.py, 700 generated programs, grants W from 1 up to 26, then six older suites): 3,214 runs are refused at this place, 465 of them inside open subjects; compared in stdout, stderr and exit for the regular evaluator, the probe image, and with an output that can't be written (/dev/full). **M093 never differs.** Planted beside it: leaving a hold of all remaining work (C2) is noticed in 449 regular runs and in all 3,214 of the probe image; leaving a hold of nothing (C1) is noticed by the probe image only.
- INFERENCE: it would begin to matter if later code opened a view after a refusal: Core.view refuses a Terminal account, not an Open one. It stays a guard worth keeping.
- NOT RUN: exhausted memory between the refusal and its record. By reading it takes the same path as an output that can't be written.

## 4. Recommendation (PROPOSED)
1. Add the 41 N* and 0281-* documents, not the 11 copies. All 41: they cost almost nothing, and each is needed for a fault of its own.
2. Add J1, J2, F24, F27, F28, F29, F30. J1 returns one value and shows seven of the missed faults, J2 is one held stop and shows three. J1's price I haven't worked out by hand; its result I have.
3. Keep all of edition 3's own 200.
4. Correct the selection of N38 and N40.

## What I didn't run
NOT RUN: the b16 admission suite and compiled programs on my faults; the 1,315 earlier starts (only the five that are delivered as files); the author's scripts, on purpose. F28 and F29 concern the reader of the reference only.
