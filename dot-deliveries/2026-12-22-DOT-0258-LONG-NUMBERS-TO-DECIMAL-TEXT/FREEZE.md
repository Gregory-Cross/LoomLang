# 0258 — finite desk panel and claims, frozen before run

PROPOSED: canonical unsigned naturals over 32-bit little-endian words, conversion in base 10^9 by repeated natural division, 64-bit intermediate, immutable input and separate output. A 96-bit fixed-point constant is represented as three 32-bit words, with a two-by-three multiply and only uint64_t temporaries. For 1 <= b <= 2^64-1 physical bit width (zero represented by width one), predict a decimal size upper bound at most one above the exact count. Prove it via an exact rational logarithm enclosure, not binary floating point. Physical host adapter also checks byte spans <= PTRDIFF_MAX and representable in size_t.

The healthy finite desk panel compares the width-faithful Python transcription with Python's str of:
- every integer 0..199999, inclusive;
- 2^k, with k=0..3999, and both nonnegative neighbours (base value bit length <=4000);
- 10^k while its bit length <=4000, with both nonnegative neighbours;
- 10000 deterministic random positive canonical naturals, uniformly chosen word count 1..200, each low word arbitrary uniform 32-bit, top word uniform 1..2^32−1. Random seed 25820261222.

All three neighbour attempts counted separately, even if duplicate values across cases. Independent size check: Python's bit_length and str length, exact interval arithmetic, exact multiplication of the 96-bit fixed constant by bounded width. Record group counts, inner limb iterations, size slack counts, and sums. All recorded sizes are modest and used only for ordinary arithmetic correctness. No performance claims, no native build, no compiler import, no malformed memory, failure injection or resource-exhaustion trials. Serial check under flock and 1 GiB virtual memory cap. Use only four sealed public source files; no current m1_nat_decimal body is bound. Compare with single-digit repeated division as an explicitly conditional reference method, not a runtime observation.
