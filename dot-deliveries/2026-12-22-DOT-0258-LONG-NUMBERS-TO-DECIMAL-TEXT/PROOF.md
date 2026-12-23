# 0258 — mathematical proof of the candidate

**Standing:** PROPOSED code; INFERENCE proof for its stated successful-path contract and ordinary natural arithmetic. No native compiler was invoked, no source installed, no physical allocation or failure path executed. Line ranges in this proof are physical lines of the frozen `decimal9.c.txt`.

## 1. Domain and memory contract

Let B = 2^32, R = 10^9. The input denotes a nonnegative integer X = sum_{i=0}^{n-1} x_i B^i. There are n >= 1 initialized readable uint32_t words at x->limbs, in this order. Every x_i is in [0,B); n=1 permits zero, and for n>1 the highest word is positive. This is the canonical word order and trimming convention indicated by the supplied `a1_nat.c` at 42–46,75–90,92–115. The header exposing the actual m1_nat declaration is not supplied; the candidate uses only the observed field names and sizes implied by these uses, so ABI/layout agreement is a separate integration premise.

The caller supplies a separate live writable char* slot `out`, not overlapping the input descriptor or its extent; if that slot owned a previous allocation the caller remains responsible for it. There is no concurrent mutation of x. All referenced object extents and ordinary malloc/memcpy/memmove/free semantics are caller/platform premises. The null/count checks do not certify arbitrary pointers. The host adapter accepts only the C widths and size conditions in 9–12, and exact computed bit width b in [1,2^64-1] (b=1 for zero). Let U be the integer upper bound proved below. Scratch extent: exactly 4n bytes; text allocation: exactly U+1 bytes. Additional constant automatic arrays in the size helper are 3+2+5 uint32_t words (40 bytes of array payload); scalar locals, call machinery, allocator headers and alignment are constant host overhead not measured. The size helper returns before either allocation. Peak explicitly allocated bytes on success: 4n+U+1, excluding input and platform bookkeeping. Byte counts are requested allocation sizes, not an allocator's measured footprint.

The output logical string is canonical decimal, exactly d digits followed by one NUL, with zero represented by `0`. Because U is d or d+1, there is at most one unused byte in the returned allocation; memmove does not resize it. Callers free the returned pointer. The source is never written or freed; scratch alone is overwritten and freed. On any return false, *out is unchanged. Nonrepresentable host extents and allocation failure are physical adapter outcomes, not semantic refusal, allowance exhaustion or evidence of a Loom judgment.

## 2. Whole-number bound (14–30, 40–49)

For X>0 let b=floor(log2 X)+1, so 2^(b-1) <= X < 2^b. Define alpha=ln(2)/ln(10), Q=23850053418134191015272426711, S=2^96, r=Q/S. The actual algorithm uses only shifts, addition and uint64_t multiplication; alpha is used solely to prove its rational bound.

To certify Q, for t>1 set z=(t-1)/(t+1), so 0<z<1. Integrating the geometric series for 1/(1-z^2) gives

ln(t)=2 sum_{j>=0} z^(2j+1)/(2j+1).

After N terms the tail is positive and bounded above by
2 z^(2N+1) / ((2N+1)(1-z^2)).
Indeed, replacing each denominator 2j+1 by 2N+1 increases each positive term; summing the remaining geometric series gives the bound. Evaluating at t=2 and t=10, N=200, gives positive intervals [L2,H2] and [L10,H10] with strict interior, hence

L2/H10 < alpha < H2/L10.

The finite rational inequalities
(Q-1)/S < L2/H10 < H2/L10 < Q/S,
H2/L10 < 1/2,
H2/L10 + (2^64-1)/S < 1
are verified by exact Fraction arithmetic in desk.py's certificate, with N and Q fixed above (integer cross-multiplication only). This is a finite checkable certificate for the rational enclosure; no numerical logarithm approximation is required to evaluate it. The root also made a separate numerical cross-check at decimal precision 100 for 1008 symbolic 64-bit widths; this corroborates, not replaces, the exact inequality proof.

Let U=floor(bQ/S)+1. The true decimal digit count d=floor(log10 X)+1 obeys

floor((b-1)alpha)+1 <= d <= U.

Furthermore b r-(b-1)alpha = alpha+b(r-alpha) < alpha+b/S <1. Floors of two reals separated by less than one differ by at most one. Thus 0 <= U-d <= 1, for every b in the explicit width domain. For zero b=1 and U=1=d, since 0<r<1/2. The width domain is essential: a fixed rational estimate cannot be claimed at-most-one slack for arbitrarily large unbounded b.

C 15–19: Q's three words and b's two words are their base-B expansions (Q<2^95, b<=2^64-1); the product fits five words. The array p starts all zero. 20–28: at row i, previous products a[h]Q B^h for h<i are already stored. At position i+j, v=a[i]q[j]+p[i+j]+carry. If each factor, old word and carry is in [0,B), v <= (B-1)^2+2(B-1)=B^2-1=UINT64_MAX. The low assignment stores v mod B, the carry v div B. Processing the three positions therefore adds a[i]Q shifted i positions, keeping the weighted sum exactly. At row i the carry destination i+3 has never been touched (i=0: index 3; i=1: index 4); writing the final carry gives the precise updated value. Induction on i gives product bQ. Every a[i] access has i in {0,1}; q[j] has j in {0,1,2}; p[i+j] and p[i+3] have index 0..4. Carry remains below B. 29: product high words p[3],p[4] denote floor(bQ/B^3); shift of the uint64_t cast by 32 is exact. OR combines disjoint bits. Since r<1/2 and b<2^64, floor(br)+1<=2^63, so +1 is safe.

40–44: `hi` was validated as the top word of a nonempty valid extent; iterating t>>=1 counts its binary digits exactly; for zero we set top=1. The count is 1..32. 45–46: n-1 is defined, and checked against floor((UINT64_MAX-top)/32) before multiplication and addition. Thus b is exact, with no wide intermediate or wrapped computation. 47–49: U from size helper is a uint64_t representable positive value; the strict comparisons U<SIZE_MAX and U<PTRDIFF_MAX ensure cap=U+1 fits both types and an allowed byte span. No bit width is truncated.

## 3. All other line obligations

| C lines | INFERENCE: obligation and proof |
|---|---|
| 1–7 | Candidate text uses the supplied runtime header plus ordinary C headers. It assumes their standard declarations, not an installed integration. |
| 9–12 | Require 8-bit bytes, 32/64-bit exact unsigned words and at-most-64-bit relevant host integer types. PTRDIFF_MAX<=SIZE_MAX validates the explicit cast. Passing these compile-time conditions is an independent-review premise. |
| 32–37 | The contract is explicit: separate output slot/live valid descriptor. Short-circuit checks establish non-null nonempty input before any indexing. Copying count is exact size_t. No pointer validation beyond the stated premise. |
| 38–39 | n<=SIZE_MAX/4 and n<=PTRDIFF_MAX/4, so n*sizeof(uint32_t) fits size_t and an allowed byte span. No dereference of a would-be huge allocation is attempted by this proof. |
| 40–49 | Width and output cap, proved in §2. Noncanonical zero highest word for n>1 is rejected; zero n=1 is allowed. |
| 50–54 | The requested scratch array and text allocations have positive checked extents. On first failure no allocation is retained; on second failure scratch is freed. On success scratch is a distinct fresh object, and copying exactly n words respects input and scratch extents; input is unchanged. Library call cost and actual host allocation are not inferred. |
| 56–58 | k=n is number of active words; pos=cap-1=U is a valid text offset. The NUL is written there, radix a positive uint32_t constant less than B. |
| 59–66 | Single descending pass divides the current active natural exactly by R, returning remainder r. Proof below. All indices <k<=n and intermediate v<RB<2^62 fit 64 bits. |
| 67 | Short circuit prevents k-1 at k=0. Each decrement removes an actual leading zero only, preserving value; internal representation may be empty exactly when quotient is zero. k remains in [0,n]. |
| 68–72 | A succeeding nonzero quotient means this remainder is not the highest decimal group; emit exactly nine digits via repeated /10. r<R, so after nine divisions r=0. Zero digits are not omitted. Each --pos valid by §4. |
| 73–77 | Final quotient zero: remainder is the highest group (nonzero except original zero). A do-loop prints at least one digit and exactly its canonical length; no leading zeros. Every access valid as below. |
| 79 | Reiterate only for positive quotient. R>1 and current positive integer strictly decreases, so termination is forced; for zero the initial pass finishes. |
| 80 | cap-pos=d+1 includes NUL. Source [pos,cap), destination [0,d+1) lie within same allocation; memmove permits overlap. The resulting canonical string starts at s[0]. Allocation remains cap bytes; unused trailing byte is not part of the string. |
| 81–83 | Once done, scratch freed exactly once; s ownership transferred to *out only now. No source write or free. Returns true. |

## 4. Division invariant and decimal emission

At the start of each inner pass, the active words give integer A>=0, with k=n initially or canonical positive quotient after trim. Process positions high down to low. Suppose the already processed higher prefix P has transformed to quotient prefix Qp and remainder r with P=R Qp+r, 0<=r<R. Appending the next base-B word x_i gives PB+x_i = R(Qp B+q_i)+r', where v=rB+x_i and q_i=floor(v/R), r'=v mod R. This is precisely 63–65: r<<32 and the word have disjoint bits. Bounds v<= (R-1)B+(B-1)=RB-1 < 2^62 < 2^64, q_i<B, r'<R. Thus cast to uint32_t is exact; the quotient words and remainder after all positions satisfy A=R A'+r. Only the current word is overwritten, while future lower words are read unchanged. The descending loop does not decrement zero.

After t group passes the original X=R^t A_t+sum_{j=0}^{t-1} r_j R^j, by substitution in the division identity. Starting with pos=U and NUL at U, the algorithm writes lower group r_0 first but backwards within the group from least significant digit. When A_1>0, exactly nine positions are filled; then the next group is written immediately to their left. By induction after every non-final pass the suffix represents the lower 9t decimal positions, padded to length 9t. On the final pass A'=0, the top r positive for every positive input because the final predivision A is positive and less than R; its canonical digit length l is 1..9. For input zero r=0 and the do-loop writes one zero. The final resulting total d=9(g-1)+l is canonical and satisfies X represented by these groups. In particular if X=10^9, low remainder 0 produces nine zero characters; highest group 1 is one character. If X=10^9+1 low group 1 produces 000000001. These are mathematical contrasts, not actual native executions.

Safety of every write follows independently of the placement: by the group identity and canonical high-group rule, the total number of required writes is the exact decimal count d. After h writes pos=U−h. Before each write h<d<=U, so pos>=1, --pos cannot underflow, and offset is at most U-1. The NUL at U is never overwritten by a digit. This uses the bound theorem, not an assumption that a malformed buffer behaves safely. At completion pos=U−d in {0,1}, hence memmove length cap-pos=d+1. For zero the same argument holds with d=1.

## 5. Paper compiler reading (not actual compilation)

- No C float types, no wider-than-64 scalar arithmetic and no whole-number multiply exceeding 64-bit bounds. All high/low halves are assembled with shifts of exactly 32 on uint64_t and shift-by-one on uint32_t; no shift by the operand width. uint32_t narrowing is either the intentional mod-B low word in the proven product or already below B.
- The 96-bit constant is three words, not a nonstandard C literal. Each size_t loop counter is bounded by 5, 9 or n; the main descending pass decrements only positive i. The bit-count loop top<=32. All x->limbs indexing and byte multiplications have established spans. Character codes '0' through '9' are contiguous in C; converting the sum produces one decimal character, and NUL is explicit. The program requests an 8-bit-byte adapter, not an ASCII proof for other encodings.
- Guards precede count multiplication, top indexing is inside validated extent, width multiplication is checked, and cap+pointer spans are representable. Aliasing contract and live extent cannot be validated by the natural arithmetic proof: they are caller premises. Fresh allocations separate input, scratch and output; memmove is specifically overlap-safe.
- Successful-copy and group loops initialize each accessed scratch and digit value. Each malloc failure has a single clean path and leaves *out unchanged. Only the scratch object is freed on success; caller owns the new returned text. The allocation contains a NUL-terminated canonical string, not a binary buffer to expose byte-for-byte past the NUL.
- Exact C syntax, header declarations, compiler diagnostics, link, allocator footprint, physical liveness, native output and current record byte comparison are NOT RUN. This text is a candidate for the independent reviewer, not a postimage or a runtime replacement.
