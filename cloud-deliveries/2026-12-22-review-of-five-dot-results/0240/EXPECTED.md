# 0240 - expected, written before the report was opened

Read first: PROGRAM-INPUT.md, E3/EDITION.md (E3-a to E3-e), the six start documents, the hand-off. Not read: REPORT, TABLES, FORECAST, FREEZE, bounded.py.

Mathematics
- Perfect matchings of t points: (t-1)!! = 3, 15, 105, 945 for t = 4, 6, 8, 10.
- Entry(a,b) = 1 iff the union of a and b is one cycle through all t points (Hamilton cycle; a = b gives t/2 double edges, so 0 for t >= 4). Diagonal 0, symmetric.
- Ones in each row: (t-2)!! = 2*4*...*(t-2), i.e. 2, 8, 48, 384. The task's "6/120/5040" cannot be ones per row (105 columns only); perhaps ones in total of something else, or the number of orderings (t-1)!. Total ones: 3*2=6, 15*8=120, 105*48=5040, 945*384=362880. So 6/120/5040 = (t-1)! must be the total ones.
- Rank over the field with two elements: 2^(t/2-1) = 2, 4, 8, 16 (known for this matrix; to be computed at t=10 directly).
- Smallest breaking case: t=2 (matching {01}, one double edge = one cycle through all points, matrix [1], rank 1 by the formula, while main returns the literal 0 for t < 2 only); odd t (no matching: program must not be claimed right); t > 8 (table lookup `encode` stops at eight points: main takes the scan path only for t > 8).

Program
- E3 prices; jump only to self in whole-result position; every other call opens a frame. fold: main, pairings, enumerate, children, restore = 5. eight: xorrows calls itself inside a tuple, so its depth grows with the row width: first remaining width N-1, calls floor((N-1)/8)+1, plus main and eliminate: t=8 floor(104/8)+1+2 = 16; t=10 floor(944/8)+1+2 = 121.
- Record lines: one per paid event, two per analysis reached, one per let, one projection.
- Documents: declarations as an object are allowed; no case analysis may stand (through lets) under add, compare or get; every call argument has its own paid supplier; the descriptor digest and the two bodies' common batch/start name need a look.
