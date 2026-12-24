# 0596 independent pre-measurement tariff forecast

Read only task point1 and exact final E4 price page SHA256 a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d, with unchanged E3 Add tariff previously exact bound. No code execution, author forecast/implementation/results. Hand-derived formula for n=2^k (k=2..9). Prices below sum operation quotes only, exclude reads/ordinary call/loop guards, constructing masks/shift constants, entry, representation conversion and output. Use input actual natural width n, not merely ambient n coordinates. bits0=1. Full-width dense input all ones for popcount; parity folding full-width any x, accumulator bit0/1.

## Parity

Shift scan: for each current width a=n,n−1,...,1, do low AND1, XOR to 1-bit accumulator, SHR1 (including final to0). AND cost a+4+4bits(2(a+3)), C1; accumulator XOR21/1; SHR1 cost3a+2+4bits(2(a+2)), C=max(1,a−1). Therefore total W=Σ[4a+27+4(bits(2(a+3))+bits(2(a+2)))]=2n²+(29+8k)n+28k+4 for powers2, C=n(n+3)/2+1. Derivation uses B(n)=sum bits(i),i=0..n−1=(k−1)n+2 and sum p terms=2kn+7k+1. O(n²) due paid intermediate shifts, not unit-time bit arithmetic.

Fold: x←x xor (x>>s) for s=1,2,4,...,n/2; then x&1. At step j (s=2^j), low bit eventually parity of original bits indices [0,n); induction shifted XOR doubles group offsets, overlapping past width n contributes zero. Top bit remains1 because right operand lower width, so actual x width n each step. Shift amount b=j+1. SHR reserve R=n at s1 (l=0), else n−s; W=n+2b+2R+4pS, pS=bits(2(n+2))=k+2, C=n−s. XOR W=4n−s+4pX+1,C=n, pX=bits(2(2n−s+2))=k+3 for s1,2 else k+2. Final AND W=n+4+4bits(2(n+3))=n+4k+12,C1. Summing gives **fold W=7nk−2n+9k²+22k+25; C=2nk−n+2**. O(n log n) with repeated full-width XOR. If x0 or short actual width, fixed ambient-width folding may waste far-shifts and XOR; early adapting to actual width or stop at x0 can improve. No proof of minimum possible algorithm.

## Popcount

Shift count same low AND then SHR1, but ADD bit to natural accumulator count. Dense all ones, count preceding width bits(i), i0..n−1. ADD W=4a_count+4+4bits(2(a_count+3)), C=bits(i+1). Sum from shift-parity W subtract21n add those: for k≤4 W=shiftParity+(4k−5)n+8, for 5≤k≤9 W=shiftParity+(4k−1)n−56. C=n(n−1)/2+kn+k+3. This is dense, not all words. Sparse `x & (x−1)` clears one set bit per iteration, t iterations instead of n; can win at low weight, still paid per-width operations, dense worst quadratic.

Parallel group count (not XOR parity): ready mask M_j has low s bits set in each consecutive 2s group, s=2^j; x←(x & M_j)+((x>>s)&M_j). Inductively every s group stores count of original group, fitting width j+1≤s for power-of-two group s (s1,2 equality), so addition of pairs cannot carry outside 2s group; result after k stages is full popcount, no final AND. Masks may be supplied literals; constructing them is a separate cost. For full all-one input, prior width A=n−s+j+1, mask width M=n−s, low half/count width L=n−2s+j+1; both AND results and shifted value have width L, ADD result L+1. SHR reserve R=A at s1, else L. Left/right AND quote respectively A+3M+4p1+1, M+3L+4p2+1; ADD 5L+3+4p3; SHR A+2(j+1)+2R+4pS. Each stage C=4L+1. Work base sum **16nk−26n+7k²+12k+28 +4Σ(p1+p2+p3+pS)**, where p1=bits(2(A+M+2)), p2=bits(2(M+L+2)), p3=bits(2(2L+2)), pS=bits(2(A+2)). Construction **4(k−2)n+2k²+3k+8**. On general sparse values widths and masks may alter costs; fixed mask constants need correct n and no hidden conversion. This is independent candidate algorithm for comparison, not predicted exact author's implementation.

## Hand table W/C, operation quotes only

|n|shift parity|fold parity|shift popcount dense|parallel group popcount dense|
|--:|--:|--:|--:|--:|
|4|272/15|153/14|292/19|248/22|
|8|640/45|324/42|704/58|559/67|
|16|1604/153|673/114|1788/191|1184/180|
|32|4400/561|1416/290|4952/664|2547/457|
|64|13292/2145|3041/706|14708/2409|5588/1122|
|128|43848/8385|6636/1666|47248/9034|12455/2687|
|256|155108/33153|14601/3842|162988/34699|27940/6304|
|512|576256/131841|32184/8706|594120/135436|62671/14533|

Group p-sums by n ascending:36,64,97,139,189,248,314,388 (explicit integer width formula above). Dense block method W wins all tabulated sizes; C loses n4,8 then wins n16 onward. Fold parity W/C win all displayed full-width sizes against direct scan including final shift. Omitting final shift lowers scan W17/C1, not reversal of W; may affect tiny C tie. Early-finish based on x=0, sparse clear-lowest, fewer steps for shorter actual words, precomputed parity chunks, mask construction and input validation alter comparison. Formula for whole checker requires actual parity invocations per row, row XOR for UNSAT, width of dot products, shifts used to inspect witnesses, guard costs, exact matrix shapes and grant. Expect parity folding disproportionately helps dense SAT; UNSAT already XOR-dominated and may change little; P13 parallel group popcount may eliminate much of dense shift-count inversion but conversion/masks/loop/word mix can outweigh savings, not a universal cheaper-price claim. No measured table compared yet. No host wall-time/memory inference from W/C.
