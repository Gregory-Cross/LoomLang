# Every cycle type has an inv = maj representative

**Claim (computer-assisted).** For each partition of n≥1 there is a permutation t of 0,…,n−1 of that cycle type with inv(t)=maj(t).

Define des(t) as the number of positions i=1,…,n−1 with t[i−1]>t[i], maj(t) as the sum of these positions, inv(t) as the number of inverted pairs, and D(t)=inv(t)−maj(t). Fixed points may be appended at the high end of a word without changing any of these statistics. The identity handles partitions with only fixed points; otherwise remove the ones and construct the other cycles.

## 1. Layer identity

Take an outer permutation w of length L and cut a (0≤a≤L), and an inner permutation t of length N≥1. Replace every outer value ≥a by that value plus N. Insert t+a between the first a outer letters and the remaining L−a letters. This inserts the same label interval in both the domain and codomain, so preserves the two cycle structures and forms their disjoint union.

Let d=1 if the old cut is a descent and 0 otherwise (also 0 at endpoints). Let ℓ=1 if the left joint exists and its outer letter is ≥a, and r=1 if the right joint exists and its outer letter is <a. Let c count outer values ≥a before the cut, and j count old descents strictly after the cut. Exactly c low letters lie after the cut. Thus 2cN inversions cross the inner block, in addition to inv(w)+inv(t). The old descent at a is removed; inner descents' positions increase by a, after-cut descents' positions increase by N, and the new joints have weights a and a+N. Consequently

    A = 2c−j−r,       C = D(w)+a(d−ℓ−r),
    δ = des(w)−d+ℓ+r,
    D' = D(t)+AN−a des(t)+C,    des' = des(t)+δ.

## 2. Finite state equation and growth

A triple (x,h,z) represents a word of length N if x=N−2 des(t) and 2D(t)=hN+z. Such a representation need not be unique. Goal h=z=0 guarantees D=0 at every N. With the layer above,

    H = h+2A−a,
    (x',h',z') = (x+L−2δ, H, z+ax+2C−HL).

This follows by substituting 2 des(t)=N−x and expressing the new quantity with length N+L; no dependence on N remains.

To grow a designated last cycle already containing both extremes of t, layer a 4-cycle w with 1≤a≤3. Exchange the adjacent values a−1 and a, or a+N−1 and a+N. These are in distinct cycles: the former pair touches the least inner label, the latter the greatest. Left composition by their transposition merges the two cycles (cut their incoming arcs and cross-join); every other cycle stays unchanged. The merged cycle contains both extreme labels of the new word. Restrict the outer value involved in the exchange to a written position i outside {a−1,a} (zero-based indices before insertion). Its resulting position cannot be adjacent to any inner position, for every N. Exchanging consecutive values at nonadjacent positions changes no descent: all comparisons with third values stay the same. It changes inv by +1 if the lower value stood first, otherwise −1. Thus use the same state equation, adding that fixed ±1 to C, with δ unchanged. No hidden position property of the inner word is needed.

## 3. Finite language and certificate

Use phase 2, phase 3, and phase L, the latter requiring a designated cycle containing both extremes. Start from one or two 2-cycles, one or two 3-cycles, or one cycle of length 4,5,6,7. For 2-cycles use one or two according to parity then append pairs (outer cycle type (2,2)); if 3-cycles occur, add one if odd then pairs (3,3); if there were no 2-cycles start the analogous 3-phase. For each later part m≥4 use a single outer cycle of length b=4+(m−4 mod 4) with internal cut, then (m−4)/4 rounded down growths. If there were no small cycles, start on the first b-cycle. This generates all partitions (after discarding ones), and ensures the extreme-label invariant whenever growth is used. Allow the following transitions:
- phase 2: add 22 and stay 2; add 3 or 33 and enter 3; add 4/5/6/7 and enter L.
- phase 3: add 33 and stay 3; add 4/5/6/7 and enter L.
- phase L: add 4/5/6/7 or grow G; stay L.

For an operation let T(S) be the union of transformed triples over S and the permitted outer words/cuts/merges. All maps have genuine word witnesses. Restriction to |x|≤4, |h|≤3, |z|≤12 drops states conservatively. A row of the finite table is a set of alternatives: each triple has *some* valid word for the same current partition and phase, not necessarily the same word as another triple. Each root row is attainable by its specified base type; every required transition points to a row contained in that operation's image. Monotone inclusion yields the inductive property along every finite allowed construction. Every row contains a goal, hence after the final operation its partition has the required representative.

**Finite part.** The table below is a reduced 37-row certificate. It has 144 state memberships (42 distinct triples); 8 prescribed root containments, 197 phase edges, 34 explicit root-state witnesses and 636 edge-target witness obligations. These were checked independently of the search, by recomputing actual small outer-word cycle types, cut constants and merge conditions, root words and each target state's preimage. The raw full certificate and trimmed table, per-target root/edge/gadget witnesses and checker are accompanying exact files. A reader may check each row by those elementary arithmetic and permutation calculations; the displayed destination means inclusion, not equality. This finite verification (not checking finitely many n) is the computer-assisted part of the proof. No correctness of older conjecture counts or any unbound reviewer script is used.


State IDs: 0=(-4, 0, 0); 1=(-3, 0, 0); 2=(-2, -1, 4); 3=(-2, 0, 0); 4=(-2, 1, -2); 5=(-1, -1, -1); 6=(-1, -1, 1); 7=(-1, 0, 0); 8=(-1, 1, -3); 9=(0, -3, 0); 10=(0, -3, 6); 11=(0, -2, 0); 12=(0, -2, 4); 13=(0, -2, 8); 14=(0, -2, 12); 15=(0, -1, -2); 16=(0, -1, 0); 17=(0, -1, 2); 18=(0, -1, 6); 19=(0, 0, -4); 20=(0, 0, 0); 21=(0, 0, 2); 22=(0, 0, 4); 23=(0, 1, -8); 24=(0, 1, -2); 25=(0, 1, 0); 26=(0, 1, 2); 27=(0, 2, -4); 28=(0, 2, 0); 29=(0, 2, 4); 30=(0, 3, -6); 31=(1, -1, -1); 32=(1, -1, 3); 33=(1, 0, 0); 34=(1, 0, 2); 35=(1, 1, -1); 36=(2, -1, 0); 37=(2, -1, 2); 38=(2, 0, 0); 39=(2, 1, 0); 40=(2, 2, -4); 41=(4, 0, 0)

Roots: 2→0, 22→1, 3→2, 33→3, 4→4, 5→5, 6→4, 7→5. Each row is a phase, its triple IDs, and its required transitions. A target row must be contained in the one-step image. All states listed in a row are simultaneously available as alternatives, not a single word.

|Row|Phase|State IDs|Required transitions op→row|
|---:|---|---|---|
|0|2|10,12,17,20,24,27,30|22→6, 3→7, 33→8, 4→9, 5→10, 6→4, 7→5|
|1|2|2,3,12,16,19,23,39|22→11, 3→12, 33→13, 4→14, 5→15, 6→4, 7→5|
|2|3|32,33,34,35|33→2, 4→16, 5→17, 6→5, 7→4|
|3|3|16,17,20,25|33→3, 4→18, 5→5, 6→4, 7→5|
|4|L|20,25,38|4→19, 5→5, 6→4, 7→5, G→20|
|5|L|6,7,33|4→21, 5→4, 6→5, 7→4, G→22|
|6|2|13,17,19,22,26,27,37,38|22→23, 3→24, 33→3, 4→25, 5→10, 6→4, 7→5|
|7|3|6,7,8,31|33→2, 4→26, 5→4, 6→5, 7→4|
|8|3|11,16,20,38|33→3, 4→4, 5→5, 6→4, 7→5|
|9|L|16,20,25|4→27, 5→10, 6→4, 7→5, G→9|
|10|L|5,7,33|4→16, 5→4, 6→5, 7→4, G→16|
|11|2|0,9,14,15,19,21,27,36,40|22→28, 3→29, 33→3, 4→4, 5→5, 6→4, 7→5|
|12|3|1,5,7,35|33→2, 4→30, 5→4, 6→5, 7→4|
|13|3|11,16,20,38|33→3, 4→4, 5→5, 6→4, 7→5|
|14|L|3,20|4→9, 5→5, 6→4, 7→5, G→9|
|15|L|5,7,33|4→10, 5→4, 6→5, 7→4, G→10|
|16|L|5,7,33|4→31, 5→4, 6→5, 7→4, G→32|
|17|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|18|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|19|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|20|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|21|L|5,7,33|4→16, 5→4, 6→5, 7→4, G→16|
|22|L|5,7,33|4→16, 5→4, 6→5, 7→4, G→16|
|23|2|4,11,15,16,18,20,26,28|22→0, 3→33, 33→3, 4→34, 5→5, 6→4, 7→5|
|24|3|6,7,33|33→2, 4→35, 5→4, 6→5, 7→4|
|25|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|26|L|5,7,33|4→26, 5→4, 6→5, 7→4, G→36|
|27|L|16,20,25|4→9, 5→10, 6→4, 7→5, G→9|
|28|2|15,20,24,25,29,38,41|22→0, 3→2, 33→3, 4→4, 5→5, 6→4, 7→5|
|29|3|5,7,33|33→2, 4→10, 5→4, 6→5, 7→4|
|30|L|5,7,33|4→10, 5→4, 6→5, 7→4, G→10|
|31|L|5,7,33|4→16, 5→4, 6→5, 7→4, G→16|
|32|L|5,7,33|4→16, 5→4, 6→5, 7→4, G→16|
|33|3|5,7,33|33→2, 4→10, 5→4, 6→5, 7→4|
|34|L|16,20,25|4→9, 5→5, 6→4, 7→5, G→9|
|35|L|5,7,33|4→10, 5→4, 6→5, 7→4, G→10|
|36|L|5,7,33|4→10, 5→4, 6→5, 7→4, G→10|
