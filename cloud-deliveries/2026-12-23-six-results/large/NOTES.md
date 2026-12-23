# Large certificates (0423) and the same runs finished (0426): review

Verdict (PROPOSED): **0423 PASS WITH NITS, 0426 PASS WITH NITS.** No wrong certificate is accepted by a whole start. Every run of theirs that was repeated has their answer and price; against 0426 also their record, byte for byte.
Paths `0423/...` and `0426/...` are `dot-deliveries/2026-12-23-DOT-0423-LARGE-CERTIFICATES/...` on `origin/dot/0423-large-certificates` and `dot-deliveries/2026-12-23-DOT-0426-LARGE-RUNS-FINISHED/...` on `origin/dot/0426-large-runs-finished`.

## 1. The claim
SOURCE, 0423/REPORT.md:2: "all four fully funded E3 value/price-model runs accepted (Petersen 10, Duijvestijn square 21, Sylvester matrix 32, Hoffman–Singleton 50), and all forty deliberately wrong full objects returned natural 0." Only Petersen (whole) and the square (three parts) ran to the end there, on an older evaluator image.
SOURCE, 0426/REPORT.md:1-2: "whole historical cap rescues on current Linux evaluator", "104/104 named prior whole runs complete and agree with the exact bound paid-price model".
As I would say it: four loop programs with add, truncated sub, compare, length, get and calls answer 1 exactly on the (10,3) and (50,7) Moore graphs, on tilings of [0,112]^2 by 21 squares of different positive integer sides, and on Hadamard matrices of order 32 in bits. The four known objects, and larger ones of order 41 and 64 for the last two kinds, run whole on the evaluator of main, with records of 53 MB to 10.4 GB.
INFERENCE: the claim is not larger than what is shown. "Finished on an evaluator that streams" would be a wrong reading: the evaluator is unchanged and always writes line by line; 0423 capped its output at 64 MiB, and 0426 hashes it on the fly.
Known mathematics: Moore graphs of diameter 2; Hadamard matrices, Sylvester's construction; the simple perfect squared square of lowest order 21. Nothing new, and they say so. They do not claim uniqueness, minimality or simplicity. INFERENCE: by the uniqueness theorem of Hoffman and Singleton (cited, not checked here), acceptance does identify the graph up to isomorphism.

## 2. Proofs read on paper (0423/PROOFS.md, 0426/LARGER-PROOFS.md)
All statements hold for a WHOLE start.
- Graphs (PROOFS.md:5): right. The hypothesis that does the work is A_ij + common(i,j) = 1 for i<j together with symmetry. The degree is needed only against the star (centre joined to all), which passes every pair duty and has no girth.
- "all row checks matter" (PROOFS.md:6) is too strong. Zero diagonal and entries 0/1 follow from the rest at both sizes. Proof: let a = A_ii.
  - By symmetry and the pair equation all entries off the diagonal are at most 1.
  - If a = 1 and i has a neighbour j, then i itself counts in common(i,j), so the sum is at least 2. If a = 1 and i has no neighbour, the row sum is 1, not d.
  - If a >= 2, then i has m = d-a <= d-2 neighbours. The n-1-m others each need a common neighbour with i, so n-1-m <= m(d-1). For (10,3) this reads 8 <= 2; for (50,7) with m <= 5 it reads at least 44 <= at most 30. Both are false.
  The tests cost little and may stay. Only the sentence is wrong.
- Square (PROOFS.md:9): right. Area, containment and disjoint interiors together give a tiling, and the program tests all three. "s>0" is implied only by the theorem that no perfect squared square has order 20, so it must stay.
- Sylvester (PROOFS.md:12): right. Any Hadamard matrix is accepted, normalised or not.
- Larger: block doubling, the replaced square, 3m+1 for Schur, two disjoint palettes for progressions: all right. The tiling of order 41 is COMPOUND: the 21 squares in [7056,7280]x[5600,5824] tile a square. 0426/LARGER-PROOFS.md:8 says only that the run does not prove simplicity. 481 numbers in 6 colours and 354 in 4 colours are not records, and they say so.
- Parts of a run (PROOFS.md:2): "External reader checks exact bytes and ordered disjoint coverage". No program and no script of the delivery does this. Their three parts do cover 0..231 and carry one object digest (seen here in SUPPLEMENT.jsonl). A false whole is easy (`chunks.txt`): the disjoint squares of sides 1 to 21, which cover 3,311 of 12,544, for parts [0:116] and [116:231], and the true tiling for [231:232]. The machine answers 1, 1, 1. 0426 makes the parts unnecessary, for its runs are whole.

## 3. Attack on the programs (`attack.py`, `bigger.py`, `chunks.py`; own objects and checkers in `objects.py`)
Own constructions: Petersen as P(5,2); Hoffman-Singleton as 35 triples of a 7-set and 15 Fano planes; Sylvester as parity of i&j; the square by own dropping of the 21 sides; Paley's matrix of order 32. The checkers search breadth first, paint cells and take dot products.
- WRONG ones, all refused (53 against the four programs, all on the machine). Examples: loop, one-way edge, entry 2, entry 10^30, tuple as entry or row, row too long or short, extra, missing or repeated row, star, two 5-cycles, prism; overlapping, outside, equal or zero squares; a column with 0/2 for 0/1. A wrong kind gives 0 or option.0, never 1.
- One worth keeping, since only the symmetry test refuses it: 10 rows with ones at 123, 045, 067, 089, 168, 179, 249, 348, 257, 356. Zero diagonal, three ones in each row, A_ij + common = 1 for all i<j, not symmetric.
- RIGHT ones, all accepted: relabelled graphs, other constructions, permuted rows, Paley 32 and its transpose, complement, mirrored, turned and permuted tilings. Refused by design: other sizes, for example the same tiling with side 224, and order 16.
- Random damage, seed 20261223: 5,115 objects, program and own checker agree on all (1,695 true, 3,420 false; model only).
- One guard deleted at a time (`attack.txt`): of 13 guards, 30 of their 40 wrong certificates (Hoffman-Singleton left out) and the Petersen two-switch need only 3 (pair equation, x bound, disjointness). Mine need 11; the other two are the redundant ones of section 2. The area duty and the outer length test were not in this list. They disclose it: "Ten wrong cases are not ten independent guard mutations" (0423/REPORT.md:24).
- Larger kinds: the order 41 square (8 wrong), order 64 matrix (3 wrong) and the compact Schur and progression loops (5,653 colourings of small sizes, all or random, against an own checker) show no disagreement. 24 single changes of the two large colourings: the 7 still true are the 7 accepted.
- The literal job list of all six whole starts is exactly the full list (`chunks.txt`).

## 4. Runs on the evaluator of main (`draw.txt`, `big-runs.jsonl`; seed 20261223)
SOURCE: `mk.py` rebuilds all 107 finished starts of 0426 from their generators (read first): 107 of 107 document digests equal.
- Drawn: 16 of 0426, with answer, W, C, E, size and record digest equal in all 16. 8 of 0423, with answer, W, C and E equal in all 8. Their records come from another image and cannot be compared (they differ in length too).
- By choice: the four whole runs of 0423 as repeated by 0426, and the larger ones. All digests equal their table.

|start|W|C|E|record bytes|seconds here|peak memory of the evaluator, KiB|their column|
|---|---:|---:|---:|---:|---:|---:|---:|
|Petersen|96,943|6,052|14,237|52,991,775|1.7|11,896|76,428|
|square 21|199,601|16,086|24,189|83,435,237|6|14,348|80,268|
|Sylvester 32|2,792,612|204,943|360,796|1,333,918,134|121|102,920|101,404|
|Hoffman-Singleton|10,364,017|685,569|1,276,637|5,125,984,947|578|343,908|342,000|
|square 41|12,408,238|1,739,912|616,077|2,631,518,113|144|161,444|161,288|
|4 colours, 354|28,362,462|3,304,024|1,542,874|6,404,590,566|241|413,548|413,840|
|Sylvester 64|23,293,132|1,812,865|2,752,172|10,403,854,626|909|737,516|729,024|
|6 colours, 481|34,858,075|3,621,387|2,605,654|9,252,350,974|348|693,208|not finished|

- The one start they could not finish finishes here: colouring of 1..481, answer color_result.0, exactly the price they froze (LARGER-FREEZE.jsonl). Record sha256 is in `big-runs.jsonl`, and its first 1,250,000 lines have their checkpoint digest a07a717f...
- Own right objects, whole: Paley 32 (1.35 GB) and Hoffman-Singleton from triples and planes (5.2 GB), both answer 1 at the price of `price.py`. Times were taken on a shared machine.
- Limits of main's evaluator (SOURCE, reference/ocaml): document at most 8,000,000 bytes (driver.ml:41), 100,000 visits from the roots (program.ml:1275), open containers bounded (PROGRAM-INPUT.md:18-20), no bound on the output. Memory grows with the run (0.7 GB at 10 GB of record).
- The flat colouring programs, not launched by them: visits are 413,095 and 145,464 (they give correct lower bounds 173,520 and 108,414). The first document would also be 18,790,744 bytes, over the 8,000,000 limit, which they do not mention. The second was started here and refused with exit 2 after 262 s: "the walk of the admitted roots reached its bound of 100000 entries".

**Finding, memory column.** 0426/REPORT.md:6 and :9 and TABLE.md give "per-child peak RSS" from `ru_maxrss`, which also counts the launcher's image before exec. 101 of 107 values lie between 76,000 and 81,000 KiB, for records from 25 KB to 362 MB (`tables.txt`). The evaluator itself needs 11,896 KiB for Petersen, and 0423/REPORT.md had 11,112. Values above 100,000 are right. No verdict rests on it.
Nit: all their starts say `build: historical-linux-dot`, also on the current image. The digest depends on it, so leave it and say so.

## 5. Prices
The price list (0423/PROOFS.md, "Price formula") is enough to write an own evaluator: `price.py` gives answer, W, C and E of every run above. Sizes they did not measure (Hadamard 2, 4, 8, 12, 16, 20, 24; graphs K2 and C5) agree with the machine, 11 of 11 (`sizes.txt`). So the formula holds in general, but it is the evaluation rule written as a recursion, not a closed form.
INFERENCE, new closed form: an accepted Hadamard certificate of order n costs exactly E(n) = 10n^3 + (63/2)n^2 + (53/2)n + 12 events. It is fitted at n = 2, 4, 8, 12 and gives 16, 20, 24 and their 32 and 64 exactly. It must be a cubic, since the count of events per duty does not depend on the bits. W and C do depend on them: 2,792,612 for Sylvester and 2,789,984 for Paley. The orders of growth they state agree with this; they were read, not proved here.

## 6. Corrections (PROPOSED): `0423.diff`, `0426.diff`, unified, applied to copies of the branch files without fuzz
1. PROOFS.md: who checks the parts, with the false whole; which row tests are needed.
2. SOURCES.md: the article of Duijvestijn has pages 240-243, not 240-241 (from a web search, not from the article itself).
3. 0426/REPORT.md: what the memory column measures.
4. 0426/LARGER-PROOFS.md: the tiling of order 41 is compound.
A sealed folder is not edited, so the author may give these as an erratum.

## Checks seen to fail
`attack.py`: 11 of 13 deleted guards let one of my wrong objects through, so the comparison can fail. `price.py` first lacked the entry event and was off by one in E on every start. The digest test in `draw.py` separates the older image. `tables.py` with one byte count changed gives another total.

## NOT RUN / not verified
Of the 104 runs of 0426, 84 were not repeated, among them the 3-colour upper bound tree on 14 numbers (2.1 GB) and the valid 5-colour and (2,5) colourings. The programs of 0419 are not reviewed here. The timing profile and the literature behind SOURCES.md were not checked. The older evaluator image was not available. Three right Sylvester variants and one relabelled Hoffman-Singleton graph ran on `price.py` only. Runs were not put under a memory cap here; peak memory stayed under 0.75 GB.
New idea: once zero diagonal and bits are tested, one row's degree is enough (the star is the only irregular graph that passes the pair duties, by Singleton's theorem as I recall it), and a joining program that takes the parts' object once would make parts safe.
