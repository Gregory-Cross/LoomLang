PASS WITH NITS

Package 0353, a checker for Pell's equation with evidence. PROGRAM.json SHA-256 b211d875cdc1963e5cae8a72189c28bdf6f725e691e607c1b94986ad745f87c2.
No wrong certificate was accepted and no right one refused. The nits are in the text: one price ceiling is stated too widely.

## Findings, most severe first

1. **PRICE-PROOF.md line 7: the price ceiling leaves out the width of `mode`.** (SOURCE: run in both evaluators.)
   The widths b and B cover d, a0, the rows, L+1, x, y and the convergents. The checker also reads `mode`, and compares it with 0 before refusing it.
   Example: d=2, x=3, y=2, mode=2^240000, a0=1, period ((1,1,2)) is refused correctly at W=480525. The stated ceiling is W ≤ 457028.
   Accepted inputs are not affected (mode ≤ 2). Fix: PRICE-PROOF.patch puts `mode` in B. Tested on 114 wide inputs: the stated ceiling breaks on 2, the patched one on 0.
2. **PROOFS.md, "To check a minimal period": one step is missing.** (INFERENCE.)
   It shows that the period ends in a row with q=1 and that q=1 forces m=a0. It does not say why the first q=1 cannot come before the end of the least period.
   The reason is short: after q=1 the next quotient is 1/(sqrt d - a0) again, so everything repeats from there. PROOFS.patch adds it. Text only, no behaviour to test.
3. **PAGE.md line 45: "all 59 published square-free rows below 100".** (SOURCE: SOURCES-TABLE.csv.)
   There are 60 square-free d from 2 to 99. The packet's copy of the published table has no d=34. A reader who counts will wonder; 34 is also the well-known d where -1 has no solution although no prime divisor forbids it.
   PAGE.patch says so. I could not open the published table, so I do not know whether it or the copy omits 34.
4. **PROPOSED, not a fault: both floor tests are redundant given the others.**
   a q <= a0+m follows from the next row, since a q = m + m_next and m_next <= a0; in the last row it is fixed by (a0,1,2a0).
   a0+m < (a+1) q follows too: were a smaller than the floor, the next quotient would lie below 1, so its a would have to be 0, which is refused.
   Without the two tests the program has 363 sites in `loop` instead of 657, and d=13 costs W=18752 instead of 23237 (19% less).
   All 125661 test documents got the same right answers. Keeping them is a fair choice: they make the proof easier to read. A changed program needs its own review.

## Read (INFERENCE)

- The program was read site by site from its data (readable.py prints it). Every site is used once. The four example starts and the four starts in reader/ hold the same program.
- Kinds and lengths of the outer tuple and of every row are tested before use. m <= a0 and q > 0 are tested. No truncated subtraction is used where it could hide a sign.
- Interior q=1 is refused, so two periods never pass as one. This is what keeps an odd period from posing as an even one.
- The closing 2a0 is not used in the convergents. L=1 (d=2, 5, 10) is right.
- d=0, d=1 and squares: refused before any row is read, by a0 > 0 and a0^2 < d < (a0+1)^2. The pair (1,0) is refused in every mode. Mode 2 needs x=y=0. Mode 3 and above is refused.
- Minimality for odd L: the argument in PROOFS.md with u/v is right.
- The parity theorem is cited, not proved, and the packet says so. The paper itself did not open here. A search found the paper and a statement consistent with the packet's use; I did not read theorem 2.1.
- GLOBAL-BOUND.md: 15b^2+b recomputed; 817 gives 10013152; d < 2^1632 follows. It is an upper limit, and the text says the true maximum is open.

## Checked (SOURCE: files here)

| What | Count | Result |
|---|---:|---|
| Answers against my own oracle (attack.txt) | 125661 | 0 differences |
| of them to accept / to refuse | 950 / 124711 | |
| small evidence, exhaustive (d 0..8, up to two rows), each with the claims it would support | 82632 | 8 accepted, all true |
| small claims, exhaustive (10 values of d, x<12, y<8, mode<4) | 3840 | 17 accepted, all true |
| rows made by the exact recurrence with any coefficient, d<40 | 5778 | 40 accepted, all true |
| period doubled or tripled; square and cube of the solution; (1,0) | 3180; 876 + 714; 714 | all refused |
| Reference evaluator at the exact grant | 150 | same answer, balance used exactly |
| Reference evaluator, one unit less in work / construction | 51 / 51 | all cut on that axis |
| Lean evaluator: exact grant / one unit less | 1278 / 2556 | same |
| Author's table, prices W, C, E | 372 | equal; 14 squares also right |
| Stated ceiling on accepted / other inputs | 372 / 1259 | holds, except finding 1 |

- The oracle does not use the author's method: chakravala for +1, a square root of that unit for -1, enclosing fractions for the coefficients. Direct search over y <= 20000 confirmed 588 of the 968 nonsquare d < 1000.
- Page numbers confirmed: 23237 / 1968 / 3219 for d=13; the largest x for d <= 200 is 2469645423824185801 at d=181.
- The two families at ten million work, every k up to 816: 2^(2k)+1 fits exactly k=1..396, 2^(2k)-1 exactly k=1..315. W, C and E at the last fitting k equal the report. The report's bound excludes larger k.
- Planted faults, noticed: interior q=1 allowed (128 wrong answers; smallest: d=2 with its one row twice), parity ignored (92), sentinel y ignored (51), y ignored (64), m <= a0 broken (211).
- Planted faults, not noticed: either floor test dropped (finding 4 explains both); a0^2 < d dropped (then a square d fails in its first row, where q must be positive); one of two tests for an empty period (the other test is enough or the missing row is refused).

## NOT RUN

- The author's scripts, including the command on the page and the replay.
- The reference evaluator on large d; the two family maxima were priced by my interpreter only.
- The published tables and the cited paper (their sites could not be reached).
- PAGE.patch and PROOFS.patch change text only. All three patches apply cleanly in a dry run. The packet's own hash list would need renewing.
Written 2026-12-23T09:59:49Z
