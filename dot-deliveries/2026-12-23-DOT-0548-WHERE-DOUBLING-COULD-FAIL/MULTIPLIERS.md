# Multipliers and odd successors, n=1..500

SOURCE prior exact 0531, 0539 tables, this card's completed E11/E12 excess classes and direct target search. MULTIPLIERS.csv has exactly 500 rows, C(n) exact throughout, columns C3n and C2n+1 lower/upper, corresponding cost and excess changes. Equal endpoints are exact; unequal are meaningful intervals, not guessed numbers. 429/500 exact C(3n), 419/500 exact C(2n+1), 71 and 81 unresolved respectively. Full finite classes give exact value for every target within excess12, and lower B(bits(t))+13 for absent target at these widths, since complete finite cutoff covers them. Direct search improves that bound where budgets exhausted. Upper bound from legal binary chain, or using exact half/factor and appending steps; choose best. If bounds coincide even without a direct exact search, lower and constructive upper prove exact. 

First new exact-search plan from old tables/E10 classification had 269 target values, frozen before running; 58 exact and211 capped at 0.5s. After incorporating E11/E12 complete classifications, 173 unique target values still not exact direct or class data (some intervals can coincide). Frozen first20 of those at 2s each: 13 exact,7 capped. All 71 new exact search witness lines replayed (MULTIPLIER-REPLAY.log). No retained cap counted as exact from search. Reuse of 0539 search.cpp is explicit, only milliseconds deadline adjusted; algorithm not a new independent solver (E11/E12 independence separate).

## What the table says

INFERENCE: no universal increment determined solely by operand and target widths.
- C(4)=5, C(12)=11, increment6. C(5)=7, C(15)=15, increment8. Both n have width3 and 3n width4.
- C(9)−C(4)=6 but C(11)−C(5)=7, same input widths3 and odd-target widths4.
- Append double then add gives C(3n)≤C(n)+b(2n)+b(3n). Equality already fails at n2: 7 vs2+3+3=8. The early-add lemma gives a sharper odd successor upper C(2n+1)≤C(n)+b(n+1)+b(2n+1); still only upper.
- For E(n)=C(n)−B(b(n)), conjecture E(3n)≤E(n)+2 fails n5: E5=2 and E15=6. Excess needn't be monotonic: n31 E31=9 and E93=8 (first exact negative triple difference); n67 E67=7 and E135=6 (first exact negative odd successor difference).
- Exact-row triple delta C(3n)−C(n) ranges 4..21; exact-row odd delta ranges 4..19. Triple **excess** delta ranges −4..8 (min n427, max n135,169,270); odd excess delta −2..9 (min n283; max includes256,320,344,368,384,400,448,480). These are measured ranges for exact rows, not universal or extrema over unresolved rows.

Rigorous regularity (not conjecture): 0539 finite cutoff theorem implies E(n·2^j) stabilizes after explicit finite j, and independently E(3n·2^j) stabilizes; therefore normalized triple excess change is eventually constant along any fixed dyadic ray. For e(n),e(3n)≤12 the verified theorem makes it constant from j=0. On ordinary raw-cost scale the mandatory baseline difference varies linearly in j (widths shift together by j). The odd successor is a changing odd part rather than fixed ray, so no analogous identity follows. 

PROPOSED: no simple universal formula such as fixed increment or a width-only tariff merits conjecture from this panel. The useful next question is whether C(3n) can be controlled by a bounded function of both n's verified excess and factor-chain structure, or whether the triple excess change becomes arbitrarily large in either sign. The data show possible savings as well as losses. We would test low-excess odd extremizers first and seek proof of any claimed bound.
