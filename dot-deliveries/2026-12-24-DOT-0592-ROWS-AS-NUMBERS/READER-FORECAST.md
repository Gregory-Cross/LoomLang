# 0592 blind price forecast before measurement

Only card task1 and exact price pages E3 SHA256 08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc, final E4 SHA256 a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d. No program implementation, model, author forecast or results, no code executed. These are hand tariff calculations for explicitly described small algorithms, not whole-program measured totals.

## Field-two row addition

Over F2 addition is coordinatewise XOR, NOT natural `add` on packed words (which propagates carries). Each bit is natural0/1 width1, including zero. E3 bit XOR can be implemented by compare the bits and use free analysis to choose literal0 if equal and literal1 otherwise (zero/greater both unequal). Equal-width Compare cost W=1+1+3+4*bits(8)+1+2=24, C2; chosen literal read W1. E4 XOR bit cost W=1+1+1+4*bits(8)+(1+1)=21,C1. With direct already obtained bits, only these primitive/equality result costs counted; E3 body additionally literal selection. E3/E4 ordinary local/literal reads each1/0, call fee1/0 regardless arity. No work paid for analysis branch itself. Tuple formation n bits W=2n+1,C=n+1.

For a comparable explicit unrolled row-add body: two input tuples already bound as parameters; for i=0..n−1, obtain each bit by `get(local row,literal i)` separately, W=1+1+(2+bits(i))=4+bits(i), C0. Then E3 compare+selected literal, E4 xor. Build one output tuple (no loops or inner calls). Define B(n)=sum_{i=0}^{n−1}bits(i), bits0=1. For n=2^k,k≥1, B(n)=(k−1)n+2. Thus

- E3 tuple row addition W = 35n+2B(n)+1, C=3n+1.
- E4 tuple row addition W = 31n+2B(n)+1, C=2n+1.
- E4 packed row: each n-bit row encoded number low bit column0, n supplied separately as logical ambient length if needed. For actual widths a,b, M=max(a,b), p=bits(2(a+b+2)), XOR W=a+b+2M+4p+1, C=bits(x xor y). Two local reads +2 W, so worst full width both n: W=4n+4bits(4n+4)+3, C≤n (bits0=1). Output can have smaller actual width, but reservation uses max operand widths. No tuples or conversion costs here.

| n | B(n) | tuple E3 W/C | tuple E4 W/C | packed E4 worst W/C |
|--:|--:|--:|--:|--:|
|1|1|38/4|34/3|23/1|
|2|2|75/7|67/5|27/2|
|4|6|153/13|137/9|39/4|
|8|18|317/25|285/17|59/8|
|16|50|661/49|597/33|95/16|
|32|130|1381/97|1253/65|163/32|
|64|322|2885/193|2629/129|295/64|
|128|770|6021/385|5509/257|555/128|

For explicit body above, packed wins W and C from n=1 among nonempty rows (primitive-only E4 comparison ties for n=1, wins W for n≥2; construction ≤n). This is a format-specific forecast, not absolute performance: if n=0 tuple form1/1 vs packed zero XOR21/1 plus reads, packed loses W; amortization of conversion from bit tuple to number, loop/control/call costs, retaining n and validating bounds, matrix indexing and output conversion may move whole-program crossover. The unrolled tuple body is a cheap reference; iterative versions generally add per-bit index compares, increments, calls, result accumulation, so forecast larger gains on actual row-heavy checker, not exact overall ratio. Work savings E3→E4 tuple only 4n in this design, while packed changes asymptotic width scale from n log n (index pricing) to n+log n and construction drops to actual result width. No native speed or physical memory claim.

## Test/shift/count on packed natural

For x actual width a≥1, literal 1 width1. Low bit `and(x,1)` W=a+4+4bits(2(a+3)), C1; add two obtained operand reads if variable/literal. Test high bit i by `and(shr(x,i),1)`; for b=bits(i), near b≤bits(a), R=max(1,a−l) with l=0 if b1 else2^(b−1), SHR W=a+2b+2R+4bits(2(a+2)), c=max(1,a−i); far b>bits(a), W=a+b+2+4bits(2(a+2)), c1, known result0. Add AND cost with width c and optional needed operand reads; no primitive arbitrary-coordinate bit test row here. Precomputed mask 2^i AND, optionally compare to zero, may avoid shift but its own width i+1 matters and output not a single bit. Fixed representation permits most-significant zero coordinates, but x actual width depends on contents, not ambient n.

Shift right by1, always near (bits1=1, a≥1): R=a, p=bits(2(a+2)), W=3a+2+4p, C=max(1,a−1), even if x0. Shift left by1 for x>0: R=a+1,p=bits(2(a+3)), W=3a+4+4p,C=a+1. x0 uses shl.zero W=1+1+1+4bits(6)+1=16,C1. Two operand reads extra where required. For example x width8 (nonzero), and1: W=8+4+4bits22=32,C1; shr1 W=24+2+4bits20=46,C7; shl1 W=24+4+4bits22=48,C9. x width1, and1 W21,C1; shr1 W17,C1; shl1 positive W23,C2.

No built-in popcount. Direct scan: while x>0 or exactly n passes known, low bit b=`and(x,1)`, v+=b, x=`shr(x,1)`. For n-bit positive x, widths a=n,n−1,...,1; accumulator before addition width k_i=bits(v_i)≤bits(n), initial0. Core ADD with width k_i and b1 W=k_i+1+(k_i+1)+4bits(2(k_i+3))+2(k_i+1)=4k_i+4+4bits(2(k_i+3)), C=bits(v_i+b). Total work for n scans including final shift to zero, excluding loop control/reads:

Σ_{a=1..n} [(a+4+4bits(2(a+3)))+(3a+2+4bits(2(a+2)))+(4k_i+4+4bits(2(k_i+3)))].

Leading term 4 Σ a=2n(n+1), plus O(n log n) conservative tariff terms and accumulator operations O(n log n) or better. Construction Σ [1+max(1,a−1)+bits(v_i+b)] ≈ n²/2 + O(n log n); final shift can omitted if know last step, or no iteration for x0 in while loop. Loop-control/reads/call costs not zero and not included; each compare with zero, each index increment and loop call charged. Tuple popcount direct bit get and accumulate has only O(n log n) W and O(n log n) C under same simple scan (each get O(log n), add on width≤bits(n)); packed scan may LOSE for weight-intensive workloads even if XOR is dramatically cheaper. Sparse alternative clear lowest set bit x&(x−1) counts weight t in O(t*n) word-tariff work, plus subtraction/add and loop overhead, so good when t small, no dense universal improvement. Dense adversary x=all1 has n iterations and shrinking or high repeated widths. Not a lower bound for every possible packed popcount implementation (chunk methods, precomputed tables, clever algorithms may change). Forecast for actual rank/inconsistency checker depends on XOR count vs bit test, row scanning/packing, and popcount frequency. Do not infer universal crossover for entire program; a matrix claim that only needs XOR and zero comparison should benefit most, code-distance needs popcount and may benefit less. No measured table read yet.
