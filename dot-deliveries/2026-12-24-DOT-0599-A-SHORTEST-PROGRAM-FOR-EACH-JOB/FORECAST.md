# Frozen price-table forecasts, before any evaluator run

SOURCE final EDITION.md Table E4-b, DIVISION-PRICE.md §1, bound E3
EDITION.md table. Each local/literal or ordinary call is W=1;
add/sub width quota roughly max width plus linear sweep
and p bits working fields. Compare pays width check; tuple formation
cost s+j+1 work, j+1 construction, get of tuple is cheaper than
repeated wide-arithmetic on its packed representation. A result
formation pays its actual binary width, regardless of sharing or
logical equality. These predictions are directional and width/loop
counts, not invented exact total tariffs.

1 gcd remainder O(log steps) vs O(n) subtractions only if operands
are imbalanced. Here 3n+1 reduces to 1 after three subtractions,
then n subtracts; funded divmod roughly 3a+b+6+8p+
KB+2K+3B+1; two divisions versus n+3 subtract loops. Forecast B
wins only at n>=8 or16, loses/closer small, C may be less.
2 modular pow with repeated add and modular subtraction: base/m
small, A n exponent steps, B log2(n)+1 squaring/bit steps but
mul and divmod cost high; at n4/8 possible B loses, at n>=16 win.
3 sqrt remove consecutive odd numbers n rounds vs binary search
~log2(n*n) comparisons, multiplication and midpoint divide;
B maybe loses n4, improves n>=16; if products charged quadratic
small linear loop can beat B, no universal win.
4 digits10: repeated subtract loop on dividend137n+9 with quotient
count ~15n first round vs one divmod per digit; B wins from n4.
5 popcount: scalar get/accumulate n bits vs shrinking shifts
whose total widths n(n+1)/2, and repeated mask; B loses at large n,
possible small tie. The 0592 warning applies (dense popcount).
6 parity: scalar toggle n bits vs XOR-fold at shifts1,2,4,...,
~log2 n wide operations each O(n), still O(n log n); B may win
at n4/8, crossover uncertain at n32 but better than B popcount.
7 test-set: A n doublings/reconstruction, B two shifts and or/and;
shl quote reserves 2^bits(amount)-1, at i=n/2 gives ~n reserved
result bits; still B win by n8, C lower. Shift overshoot can cost
almost double actual instruction width.
8 membership: linear tuple scan n/2 comparisons vs one shift+and,
B wins late by n8; early hit counterexample possible, far shifts
charge header only. Input conversion not billed.
9 reversal: same tail fold on arbitrary natural list, exact tie
on E4; bit primitives not a generic list operation.
10 maximum: same loop, exact tie on E4; compare stays necessary.
11 dot: A repeated add per multiplier ≤5; B schoolbook mul pays
ab+2R, width 1 multiplication might lose against a short add loop.
Forecast B mixed; not guaranteed even at large n if factors fixed.
12 equal-length binary list lex compare: A late difference n
get/compare; packed compare width/digit, B saves from small n.
Early difference may make scan cheaper if packed compares all width
or has large widths; equal length and ordered encoding essential.

Measure A at E3 as historical base, A at E4 as migration baseline,
B at E4 as rewrite; winning means strictly lower W relative to
A-E4, separately C and record bytes. Input encoding time and storage
outside grants; decode same mathematical output. Record peak RSS
as host measurement only, not logical peak live cells. This is
not a universal crossover; report first tested width after which
all remaining measured widths win, no extrapolation. Frozen grid
12×4×3 plus 4 extra membership/lex checks ×3=156 offers,
ordinary observer; no native compiled code. 4GiB cap, per child
30s, 64MiB stream, 1MiB line cap; report actual cap vs timeout.
No raw event records saved/published; one shared lock per child.
