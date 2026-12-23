# Independent hand reader: n7_divmod

Simulated internal reader; no role in the 0293 divisor design or the 0407 C author implementation. Read frozen nat7.c/h and bound m1_nat.c/h only for helper contracts, plus card requirements. The three frozen author file hashes verified from the scratch root; the initial hash command from the delivery directory had a relative-path error (no mismatch); rerun succeeded. Bound m1_nat.c/h both match card hashes. No tests, builds, execution, pointer fault injection or sanitizer; no source edits. Conclusions conditional on valid canonical owning inputs and independent empty destinations per nat7.h.

## Hand division, before any actual

SOURCE: nat7.c 89–135. Let a,b be widths, B=b+1, K=a-b+1. The buffer s holds the highest b−1 bits first; process remaining bits from k=K−1 down to zero. Each step shifts the old remainder and inserts the next digit; compares with zero-extended divisor; subtracts if >=. Width pass and emission pass begin by resetting every B bits.

**19 divided by 3.** x=10011₂ (a=5), y=11₂ (b=2), B=3, K=4. Initial s=001₂. qwidth=1.

| k | input bit | shifted s | compare to 011 | take | remainder s | qwidth |
|---|---|---|---|---|---|---|
|3|0|010|<|0|010|1|
|2|0|100|>|1|001|3|
|1|1|011|=|1|000|3|
|0|1|001|<|0|001|3|

Subtract at k2: low-to-high (u,v including borrow)=(0,1),(0,2),(1,1), writes 1,0,0 with borrow 1,1,0. At k1 subtract 011 from 011, writes 000 with zero borrow. rw=1 from last scan. Thus first pass predicts widths qw3,rw1, second allocates one uint32 limb each, skips k3 (zero quotient bit), emits bits 2,1,0 =110₂, remainder1. Expected q6,r1, 19=6·3+1. Each pass has B=3 init writes, K·B=12 shift columns, 12 compare columns, 2B=6 subtract columns, b=2 final width/emit scan. This is grouped-column accounting only, not physical operation or tariff equality: each column may read more than one bit, write or update control, and metadata/allocations are additional.

**5 divided by 6 (same width divisor greater).** x=101₂,y=110₂, both width3, B=4,K=1. Initialize 0010₂ (top two bits 10). k0 brings bit1 -> 0101; compare 0110 (first unequal at bit1 yields <), no subtraction. qwidth remains1; remainder width3 by highest set bit2. Second pass resets 0010, repeats, writes one q bit0=0, remainder bits101. Predicted (q0,r5), both single-limb. Grouped per pass: init4, shift4, compare4, subtract0, final scan3. Unlike 2/8 (width2<4, direct Q=0 and exact copy x into R), this traverses general branch and exercises no-take with equal widths. Zero divisor deliberately follows existing totalized branch Q=0,R=x; its semantic legitimacy depends on contract rather than Euclidean theorem.

## Invariants and bounds

INFERENCE: For nonzero y, initial s < 2^(b−1) <= y. Before each iteration r<y; after shift/insertion t=2r+d <= 2y−1 < 2^(b+1). Thus highest bit of prior r (index b) was zero; shift loses no information. Comparison is lexicographic most significant differing bit (rel unchanged afterwards). If t>=y, one subtraction yields r'<y and final borrow zero; if not, take=0 and r'=t<y. If prefix identity P=yQ+r holds, extended prefix is y(2Q+take)+r'. Starting Q=0 gives full Euclidean identity at last digit. This proves range, mathematical correctness, and why last scan need only b bits. Both deterministic passes see same values and same take bits; second can discard only proven-zero high quotient bits and omit only high zero remainder bits.

- Lines 5–11: room reserves n=ceil(w/32) for positive w as (w−1)/32+1 without adding31. Bound n<=PTRDIFF_MAX/sizeof uint32_t ensures size product and object limits. Actual allocation success still premise of each access.
- width helpers need initialized canonical limbs with nonzero count, valid owned backing and no high zero limb except canonical zero. m1_nat_width yields a,b>=1, fits size_t or returns NAT_LIMIT; m1_nat_copy must allocate exactly source count or fail without publishing destination. Verified helper code lines53–65,92–98.
- 126 excludes b=SIZE_MAX; 123 establishes a>=b here, so K=a−b+1<=a (because b>=1). B positive representable; scratch B allocated. 93 initial write i<B; i<b−1 => i+K<=b−2+a−b+1=a−1, safe. Else padded zero. All descending postdecrement loops terminate on zero; unsigned wrap on failed test is unused. k<K<=a and k+1<=K; i>0 implies i−1<B. Descending order is essential: reads old lower bit before it is overwritten.
- 98–106 i<B; get(y,i,b) pads when i>=b. Each compare and subtraction uses in-range s. v=bit+borrow<=2, u<=1, u+2−v lies 0..3 (no unsigned underflow); outgoing borrow is u<v. Ascending subtract order essential.
- 109 and 115 additions bounded by K and b. First-pass qw in [1,K], rw in [1,b]; exactly reserved Q,R in second pass. 111 guard k<*qw; 116 guard i<*rw. r is read from scratch i<b<B. All set calls write within reservation under these premises. No loop computes a+a, B*K or a work-price product in size_t.
- If allocation fails, locals clear; q/r only assigned at final success. ready tests distinct descriptors and emptiness. It is not a validator of arbitrary invalid pointers; input canonical and backing assumptions belong to API.

## Requested comments: concrete nits to fix

No ordinary-input semantic/index counterexample found. Card asks **every** index or size bound has a one-line reason. Existing line89 claims caller checks B,K, but actual derivation for K relies on widths' positive lower bound and the a<b shortcut. Line93 already documents i+K. Line96 has no local explanation of k<a, i<B, safe i−1, and why descending order preserves old bits. Lines98–107 need one-line comment documenting i<B, get padding, v<=2, u+2−v nonnegative, and why borrow cannot escape. Lines109–116 should explicitly say k+1<=K and i+1<=b; first pass exact widths, second guarded writes; explain why final high scratch digit zero from r<y. Proposed text, not edits:

    /* a>=b>=1, b<SIZE_MAX: B fits, 1<=K<=a. */
    /* k<K<=a and 0<i<B implies i-1<B; descend to preserve old lower bits. */
    /* i<B; y's missing bits pad zero, v<=2, u+2-v in 0..3. */
    /* k+1<=K; first pass records width; same bits on second pass. */
    /* r<y<2^b so scan only i<b; i+1<=b and emit within measured width. */

These are documentation deficiencies, not an established failing value. No full seven-function comment review claimed. Physical backing and aggregate price proof separate; no native run or performance finding.
