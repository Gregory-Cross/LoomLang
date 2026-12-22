# Conditional paper proof of ordinary word multiplication

INFERENCE from the frozen candidate and ordinary arithmetic. This is a mathematical proof of the normal path under the explicit FREEZE.md premises; it is not a certified C memory model, ABI, compiler or installed-runtime proof.

## Representation and checked lengths

Let B=2^32. A nonempty array of n uint32_t words represents the natural V(a)=sum_{h=0}^{n-1} a_h B^h. It is canonical iff the high word is nonzero or n=1. Thus [0] is the sole canonical zero, and a positive n-word input satisfies B^(n-1) <= V(a) < B^n. Words are numerical digits, not a claim about the order of bytes in memory.

For positive nx,ny, write N=nx+ny. In the candidate C, nx>SIZE_MAX-ny detects an unrepresentable positive sum before evaluating it. The conservative size guards use quotient comparisons, not an unchecked byte multiplication; n<=SIZE_MAX/sizeof *z and (uintmax_t)n <= (uintmax_t)PTRDIFF_MAX / sizeof *z imply that the byte extent of N words fits these envelopes. sizeof *z is the positive sizeof(uint32_t), not a dereference. Input extents are no larger because nx,ny<N. The actual validity, types, alignment, extent, lifetime and disjointness of x,y,z,out_count remain the caller's premises. The guard does not establish these facts by itself. A shape refusal precedes writes; the canonical top-word check uses only indices nx-1 and ny-1 in valid nonempty arrays. No result allocation or publication is performed here.

For all reached initialization stores, 0<=k<N. For each row 0<=i<nx and inner step 0<=j<ny, 0<=i+j<=nx-1+ny-1=N-2, and 0<=i+ny<=N-1. Both sums therefore fit size_t and their corresponding word indices are within z[0..N-1]. x[i] and y[j] lie in their respective arrays. Loop increments stop at their own finite bounds; even if a bound is SIZE_MAX an increment from bound-1 to bound is representable and the next test is false. The mathematical expression nx*ny counts work but is never computed in the candidate. When trimming, count>1 holds before reading z[count-1]; count starts at N, never exceeds N, and is at least 1 after each decrement. The supplied separate writable out_count is written once, with a value in [1,N]. No pointer subtraction, cross-object pointer comparison, dynamic allocation, or byte-order punning appears.

## Exact accumulator bound

Every input or result digit is in [0,B-1]. Initialize the row carry to 0. Assuming incoming carry in [0,B-1], the sum v=x_i*y_j+z_{i+j}+carry lies between 0 and
(B-1)^2+2(B-1)=B^2-1=UINT64_MAX.
All individual operations are nonnegative and their intermediate partial sums are bounded by v, so multiplication and each addition fit. Casting to uint32_t obtains v mod B and shifting right by 32 obtains floor(v/B) in [0,B-1]. Induction over inner steps gives the carry bound. Store the final carry as an exact uint32_t value. No floating arithmetic and no signed-word arithmetic is needed.

## Inner and outer invariants

Write X_i = sum_{h=0}^{i-1} x_h B^h, Y=V(y), and let Z be the radix value of all N output words at the current point. At the start of row i, Z=X_i Y. The initialization establishes it for i=0.

In row i, let c_j be the incoming carry before processing j, or the final carry for j=ny. The invariant is

    Z + c_j B^(i+j) = X_i Y + x_i B^i sum_{h=0}^{j-1} y_h B^h .

At j=0, c_0=0 gives the outer invariant. At step j denote the old word by d and let v=x_i*y_j+d+c_j. The replacement of d by v mod B changes Z by ((v mod B)-d) B^(i+j). Since v=(v mod B)+B floor(v/B), adding the new carry term at exponent i+j+1 to the changed Z yields the previous Z plus (x_i*y_j+c_j) B^(i+j); this is exactly the next invariant. The calculation does not assume anything about old words within the active row.

At j=ny, the untouched destination z[i+ny] is still zero: initialization zeroed every word, prior rows r<i wrote only indices <= r+ny <= i+ny-1, and current inner steps wrote only <=i+ny-1. Storing c_ny therefore adds exactly c_ny B^(i+ny), not a replacement of existing nonzero material. Consequently after carry storage Z=(X_i + x_i B^i)Y=X_(i+1)Y. By induction after nx rows Z=V(x)V(y). The product is <B^N, consistent with the allocated N-word representation. This proof is about unbounded natural numbers solely to describe the invariant; the actual loop uses bounded numerical words.

## Trimming and zero

Removing a zero highest word leaves the value unchanged. The loop keeps at least one word. On exit if count>1 the highest retained word is nonzero; if the product is zero, all digits are zero and count is precisely 1, so [0] is produced. For x,y both positive, the bound B^(N-2) <= V(x)V(y)<B^N shows canonical count is N-1 or N. Thus trimming is at most one word for positive products. For zero products it deletes N-1 words. The zero arithmetic path has no value-based bypass: all normal row steps still execute. The representation loop writes the entire private output, but canonical logical length is the returned count, not capacity.

## Exact normal-path counts

By control structure the initialization executes N stores, the outer loop nx rows, the inner loop exactly nx*ny multiplications and low-word updates, and the final row store nx times, even when a multiplication term or the carry is zero. Each row resets carry once. There are exactly nx*ny inner carry shifts; there are two 64-bit additions per inner term. Given final count L, trimming decrements precisely N-L times, evaluates its condition N-L+1 times, and reads z[count-1] N-L+(1 if L>1 else 0) times because the short-circuit test excludes the final one-word read. The output count is assigned once. Initialization, row and trim loop counts are mathematical, not measured native instructions or the logical reference invoice. Canonical checks read x's top word iff nx>1 and y's iff ny>1 on the healthy path. Memory apart from caller arrays consists of a fixed number of scalar loop/index/accumulator variables.

## Signedness and conversions review (paper)

The draft uses C exact-width types uint32_t and uint64_t. Both factors are explicitly converted before multiplication, preventing a 32-bit expression product. The third operand z[i+j] is also converted before addition. The sum is a uint64_t; shift uses the positive constant 32, less than width 64, and yields the high word. The low-word conversion to unsigned uint32_t is modulo B; the final carry conversion is representable, hence exact. Under the frozen target premise UINT_MAX <= UINT64_MAX, uint64_t cannot be promoted to a signed int of greater precision; an unsigned promotion if needed still has the required width. The fixed shift 32 and constants 0/1 are representable. On targets where size_t is promoted to signed int, that promotion must represent every size_t value; all reviewed index/add/subtract expressions stay in range. On unsigned size_t targets the same inequalities rule out wrap. Casting the positive PTRDIFF_MAX and n to uintmax_t avoids assuming their relative widths. No unchecked conversion of a larger bound to size_t is used. The <= and subtraction checks rely on positive operands and preceding short-circuit checks as written. None of this establishes a target's exact type availability or compiler's emitted behavior: no compile, ABI check, sanitizer, allocator integration or machine-code run has taken place.

## Reference semantics boundary

SOURCE: MUL.md 3–15 prescribes ordered obtained naturals, a header quote and work-first refusal, then funded read-only size pass, then reserve and private emission, then atomic commit. Lines 17–19 distinguish administrative quote cost from logical charge and explicitly describe separate sizing/emission scans; line 21 marks precise prices/layout/evidence as trial. For zero the reference logical binary width is one digit. E3/EDITION.md 9,15 and 21–48 name a different admitted operation set with add/sub/compare, not multiply. The current a1_nat.c 29–40 and 75–114 give current size/reserve and word-based add/sub precedent; a1_nat.h 5–14 has no multiplication API. RESULT.md 9–13 describes checked forwarding and does not license treating a correct mathematical result as already accepted. Prior 0243 REPORT.md 3,7,11,25–34 explicitly lacks C/native artifact and physical proof.

INFERENCE: a value-correct emission kernel is only a piece. It cannot perform the source's unfunded header-only quote or funded read-only size pass as written: it zeroes and stages output. It must not be called before the permitted private emission phase. A future adapter needs independent proof of sizing, charged work, resource allocation, immutable ordered references (including source-allowed aliasing, not established by this narrower disjoint-array contract), hold release/publication, capture provenance, literal/result validation, and observed/private records. No new price or supported edition row follows from this draft.
