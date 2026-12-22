# Conditional mathematical proofs (healthy canonical values only)

## Preconditions and representation

SOURCE: compiler/m2/runtime/a1_nat.c 29–40,75–114 uses uint32_t storage, sizeof(uint32_t), uint64_t intermediates, and ordinary current add/sub loops. Previous 0236 REPORT.md states conditional healthy evidence. INFERENCE: choose mathematical base B=2^32. A nonnegative value is sum x_i B^i for little-endian words 0≤x_i<B. One word [0] denotes zero; other arrays end in a nonzero word. Finite positive widths and lengths are validated. The abstract result array is fresh, independent of operands and exactly of sufficient size by hypothesis; it is not a proof of any C caller or allocation. Logical digits and physical words are separate counts. All proofs are conditional on the stated mathematical domain.

## School multiplication

INFERENCE. For m,n positive word counts, x<B^m,y<B^n so xy<B^(m+n). Therefore m+n words suffice for the value, with canonical normalization deleting only high zeros. Logical result width c=bits(xy)≤a+b by the binary analogue (also true for zero). When both widths ≥2, xy≥2^(a+b−2) gives c≥a+b−1. When a width is one its value is 0 or 1, so product width is exactly one or the other width. This proves the finite S used by MUL.md, not attainment of every possible member for any fixed input.

PROPOSED value-only pseudocode (independent zero-initialized abstract array):
  z = m+n zero words
  for i in 0..m−1:
    carry = 0
    for j in 0..n−1:
      v = z[i+j] + x[i]*y[j] + carry
      carry, z[i+j] = quotient_and_remainder(v,B)
    z[i+n] = carry
  normalize high zeros, preserving one word

Proof of row invariant: the previous rows represent sum_{h<i} x_h y B^h. At each inner step, splitting v into its low word and carry preserves exact value when that carry is interpreted one position higher. Replacing the current word plus adding x_i*y_j and propagating the old carry adds exactly x_i*y_j B^(i+j). The final carry slot i+n is disjoint from all earlier row positions (the earlier largest used index is i+n−1), and from the current inner positions; its initial value is zero. Induction proves the final sum xy. Each word and incoming carry is at most B−1; v≤(B−1)^2+2(B−1)=B²−1, and v≥0, so outgoing carry≤B−1. This is a mathematical 64-bit bound with no claim about C promotion or aliases. At most mn inner products, mn word placements, m final carry stores and ≤m+n high-word checks. No native allocator or storage extent proof is inferred.

## Positive division: binary prefix

INFERENCE. For d>0 the Euclidean pair is unique: if dq+r=dq′+r′ with r,r′∈[0,d), then d(q−q′)=r′−r is a multiple of d of magnitude strictly less than d, hence zero. For prefix of n's binary digits, start q=r=0. On digit x∈{0,1}, let s=2r+x. From r<d, s≤2d−1. Put e=1 if s≥d else zero. Update q′=2q+e and r′=s−ed. Then 2prefix+x=dq′+r′ and 0≤r′<d. Induct and obtain n=dq+r. This is exactly the simple invariant presented at DIVMOD.md 19–21, not classical estimated multiword quotient-digit correction.

Since d<2^b, s<2^(b+1); the rolling remainder needs at most b+1 binary digits. q=0 for a<b, otherwise q<2^(a−b+1), since n<2^a and d≥2^(b−1). r≤n and r<d implies bits(r)≤min(a,b), including zero. With K=max(1,a−b+1), L=min(a,b), c=3+bits(q)+bits(r)≤3+K+L, and c≥5. In the short arm q=0,r=n hence c=a+4. For positive one-bit divisor d=1, q=n,r=0 and c=a+4 too. These results prove the page's header width enclosure. They do not license evaluating the operands on an unfunded attempt.

## One-word divisor (separate ordinary value identity)

INFERENCE. If 0<d<B, use the analogous prefix argument in base B. For current remainder 0≤r<d and next input word u<B, s=rB+u≤(d−1)B+B−1=dB−1<B². Thus e=floor(s/d)<B and r′=s−ed<d. Update q′=Bq+e. The prefix equation and remainder bounds prove the next quotient word and final pair by induction. Quotient normalization changes no value. The scalar numerator fits in unsigned 64 mathematical bits; division by a positive 32-bit word suffices. This is not a C integration sketch or a claim that a particular compiler emits or licenses a particular instruction.

## Logical work compared with mathematical counts

SOURCE: MUL.md 9,17–19; DIVMOD.md 13–23, DIVMOD-ZERO.md 15–21. The tariffs intentionally price fixed logical reference layouts, reserves, size and emission passes, not word operations or elapsed time. Under the paper preconditions, school multiplication has mn inner iterations for word counts m,n; output backing m+n abstract words, no second product-sized array is required by this simple value identity. This is only a value model; a logical count-only first pass and its real observation records would require independent implementation and evidence. The proposed page's binary product-column schedule two-pass work depends on ab binary-width products. For division binary prefix uses a rounds, at most one subtraction decision per round, and an ordinary bit-buffer implementation would have O(a(b+1)) bit visits; source charges two bounded schedules plus R and T. The one-word value identity has one step per input word. This count is not a changed tariff or qualified acceleration.

For healthy values, abstract backing needed for a product of m+n words is (m+n)·sizeof(uint32_t) bytes if that extent is representable and supplied; for division logical result bound is R cells, with K and L the two natural width bounds and a three-cell tuple. The remainder math needs b+1 binary digits. These are mathematical counts, not proof of metadata calculation, capacity checks, output/header allocation lifetime or peak native memory requirement. Existing a1_space checks at a1_nat.c 29–33 concern given bits and its own target; a new row must qualify its own quote integer size, storage and staged extents. No runtime C target extent is established here.

## Missing classical algorithm

The simple prefix proof has no quotient estimate, normalization estimate error bound, classical correction loop or rare add-back path. Those are separate algorithms and obligations, not hidden in the measured conditional subtraction branch. No faster generic arithmetic algorithm/threshold, fault-triggering input, mutation, native test, or unsafe storage reconstruction is proposed or run. This packet uses mathematical value-only pseudocode and the frozen Python desk check, under ordinary healthy premises.
