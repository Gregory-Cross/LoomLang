Independent reader proposed algorithms before lead results. Separate
supplemental comparison (no tuning of primary 156). Reader gcd
early-zero/one guards equally implemented for subtract and divmod;
also doubling-rem old algorithm. n2,4 plus original n8,16,32;
generic contrast n16 uses x=257,y16, not family 3n+1. Reader predicted
early-one removes n-1 extra subtracts, so primary is a naive carry,
not a universal fair old baseline. Reader popcount x10/170/43690,
n4/8/16 exact alternating, tuple loop vs shrinking packed vs group
mask ready (input masks provided, their generation not billed);
all count exactly n/2. Reader membership mask37 set{0,2,5}, queries
0,1,2,5,6,16; tuple scan, direct dense bitmap with explicit outside
guard, fixed set compare specialized vs packed right shift. Same
output 0/1; input representation/setup boundary explicit.
Also original testset clear-bit contrast n32, position17 (zero),
expect old0 and new value set. This is separate extra control,
not changing the original already-set input. Same per-child cap.
Predictions: gcd guarded subtract closer than primary, maybe loses
modestly; group count can beat shift but not necessarily tuple;
direct indexing wins vs generic packed, early hit specialized wins.
