# 0600 independent pre-measurement network tariff forecast

Read only task1 and exact final E4 price page SHA256 a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d (old Compare unchanged from bound E3). No program implementation, author forecast/results, no code execution. n wires, s comparators, B=2^n binary input words, bits(0)=1. Prices below operation quotes, not full checker (reads/calls/indexing/tuple reconstruction, enumeration, validation, mask creation, final checks and witness extraction separately). A comparator oriented ascending sends min to first (lower index if orientation canonical), max to second. Validate endpoints distinct and in0..n−1 before counting a network proof, or explicitly define semantics of redundant same-wire comparator. Never silently ignore malformed endpoint.

## Mathematical two-step bridge

Index every binary input j=0..B−1 by its n low bits. Plane i is positive natural whose bit j is input bit i of j. On each comparator i,k, new plane i=AND(old_i,old_k), new k=OR(old_i,old_k) computed on same prestate. Coordinate j commutes with natural bitwise AND/OR, which are min/max of two bits. By induction over ordered comparator list, bit j of every final plane equals actual scalar network on binary input j. All-ones j=B−1 maps to all ones after every comparator, hence high bit B−1 of EVERY plane remains1, so actual width exactly B throughout (not merely bound, even if wires otherwise sparse). This is crucial for exact tariff, unlike usual packed rows with leading zeros.

Zero-one principle: for threshold t, map any natural a to 0 if a<t, else1. Monotone map commutes with min and max. If final natural list has inversion at adjacent i,i+1, choose t=larger value there (positive and ≤larger), so mapped 1 then0. Thresholding original input gives a binary input whose network output has same inversion. Thus if all B binary outputs sorted, all equal-length natural inputs sorted; conversely any binary witness itself natural counterexample. No assertion network synthesizes better comparator list, optimality or arbitrary algorithm sort. Comparators preserve multiset, separately necessary if “sorts” means sorted permutation rather than just monotonicity; each pair min/max is same two values, including ties.

## Per-comparator exact quote prices

Separate input bit compare: both naturals width1, Compare same-width W=1+1+3+4bits(8)+1+2=24, C=2 for order case. Free analysis returns ordered existing bit references (other local/tuple get/return reads extra). Two outputs need not build new natural cells. Across all B inputs: **24B W,2B C**. If one uses two one-bit E4 AND/OR instead, each21/1 ⇒42B W,2B C, less careful scalar baseline; don't artificially inflate baseline. Each valid network always s comparator reaches per binary input absent early failure, no early unsorted witness scan assumed.

Packed full-width operands B each, R=B, p=bits(4B+4)=n+3 for n≥1; bitwise AND/OR each W=4B+4(n+3)+1,C=B exactly (all-ones input highbit). Pair uses same old operands, not OR of updated AND; core **8B+8(n+3)+2 W,2B C**. Thus per comparator ~3× work saving vs 24B compare baseline, construction tie for comparator alone. For s multiply each W,C by s. Advantage in W >0 for stated n4..16; n1 comparator core packed50 vs scalar48 (worse); n2 B4 packed74 vs scalar96 wins, n3 etc. Caveat different output representation reconstruction/reads may shift actual crossover.

|n|B|separate Compare W|packed AND+OR W|each C at comparator|
|--:|--:|--:|--:|--:|
|4|16|384|186|32|
|5|32|768|322|64|
|6|64|1536|586|128|
|7|128|3072|1106|256|
|8|256|6144|2138|512|
|9|512|12288|4194|1024|
|10|1024|24576|8298|2048|
|11|2048|49152|16498|4096|
|12|4096|98304|32890|8192|
|13|8192|196608|65666|16384|
|14|16384|393216|131210|32768|
|15|32768|786432|262290|65536|
|16|65536|1572864|524442|131072|

## Starting numbers and representation cost (not free)

Plane i low-end pattern s_i=2^i zeros, s_i ones, repeated with period2s_i. Build within program using ready or computed shift counts. Start `(1<<s_i)-1` (s_i low ones), shift left by s_i to get initial width2s_i. Repeat once x←x OR (x<<L), L←2L at each doubling to B; high bit stays1. Compute s_i via doubling across wires (avoid exponential operation count), L via doubling. Each concat old width L=power2, shl amount L width b=bits(L), reserve R=L+(2L−1)=3L−1, price W=7L+2b−2+4bits(2(R+2)), C=2L. OR of old L and shifted2L, W=7L+4bits(2(3L+2))+1,C=2L. Thus per doubling ~14L+O(logL) W,4L C; geometric sum over L=2s_i,...,B/2 ⇒ ~14(B−2s_i) W+O(n²),4(B−2s_i) C per wire. Initial mask uses O(s_i+log s_i) W and O(s_i) C; total over i O(B), so total plane generation O(nB) W/C with substantial constants. No supplied precomputed truth tables if card says program makes them. Alternative repeated division `(2^B−1)/(2^s+1)` shifted by s yields periodic pattern but long division quote can be costly, not obvious best. B itself natural width n+1, representing B bits costs exponential, not free because “one number”. A right-shift/fold by giant amount has different tariff than constructing huge left-shift; validate/cap first. This generation is independent candidate, not promise exact author's implementation.

Tuple/list storage of n plane references: formation W=n*B+n+1 (since each plane h=B), C=n+1 even though no duplication of payload; if rebuild every comparator, that adds O(nB) W per comparator, could erase much primitive gain. Scalar bit tuple formation W2n+1,Cn+1 per input, across B. Immutable tree/index representation may reuse subtrees, different tariffs. Reading a tuple field get work2+bits(i) plus operand reads, same for packed field but scalar repeated B times; output two results may require reconstruction or updating only changed ports depending chosen representation. Whole-program forecast needs exact representation and update algorithm. Compare shared/modeled bounds and measured whole runs only when matched content/allowance. Separate scalar runs also require enumeration of inputs (forming bits or passing prebuilt corpus) and B times root overhead, not free. They may stream one at a time with O(n) live values, whereas packed simultaneously holds nB digits; logical C cumulative, not max live memory. A packed checker can use fewer event lines but much wider per-line digit displays, larger max line/record/input caps; no host runtime memory guarantee from logical W.

## Final inversion search and failure witness

For every adjacent output plane pair a,b, sorted all j iff `and(a,b)=a` (no 1→0 pair). AND full width B cost4B+4p+1,C=B, then Compare same width B work4B+4p+4,C2, total8B+8p+5, C=B+2, (n−1) checks unless early witness. Alternatively inversion mask `a AND (U XOR b)` with universe U=2^B−1, cost XOR full+AND widths maybe shorter, C actual width masks; zero iff no inversion. Construct only if sortedness check failed, or build U once. Extract one set bit position j by repeated SHR / search; naive n-bit position scan of B-bit mask can incur O(B²) logical W/C (another trap), use binary split or locate highbit via first positive half shifts with log B steps; exact width header not directly accessible to program, so explicit bound B and shift probe. Any witness binary j then rerun scalar network or recover corresponding bit j from planes to exhibit inversion. If failure early scalar enumeration stops at first bad input, comparing its cost to packed exhaustive all-input test not same work burden; report failures separately or force equal exhaustive search. Valid yes must cover all B inputs. Malformed comparator distinct from valid network unsorted.

Forecast: for moderate n and sufficiently many comparators to amortize nB generation/rebuild, packed may save substantial W and records relative to executing all inputs separately, but primitive-only C tie and generation/live payload can increase C/memory, and giant word records/caps can stop before minute. There is no universal crossover solely n independent of s, construction method, final witness work or scalar early rejection. No author table/results yet.
