# Human proof, line-bound to the frozen 0248 kernels
**INFERENCE / PROPOSED; source-bound author paper work only.** The accompanying Lean text is an uncompiled proof attempt. The following ordinary natural-number derivations are distinct from any claim of successful Lean elaboration. The source is the pinned 0248 `shift_bitwise.c.txt` (169 lines) and its `PROOF.md`; line references below are to that C text. The five natural operations' meanings and exact widths come from the proposed `docs/spec/evaluator/SHIFT.md` and `BITWISE.md` sections "Meaning and construction". Nothing below changes a price, a reference observation, an authority decision or installed code.

## 1. Domain, digits and equality

Let B=2^32 and let finite little-endian lists of natural words have each entry in [0,B). Set value([])=0, value(d::ds)=d+B value(ds), and require the bound recursively (`words`). Empty lists and trailing high zeros are admitted in the *intermediate mathematical model*, not as canonical C objects. A padded ideal selector returns zero outside its list. A canonical list is either [0], or has positive highest digit.

For any base b>0, Euclidean division gives x=bq+r, 0≤r<b, uniquely: if q<q', then bq+r<b(q+1)≤bq'+r', contradicting equality; reverse roles for the other strict case. The residue is then unique by cancellation. Repeated division gives the ith radix digit as (x/b^i) mod b. Evaluation of a bounded length-n list lies below b^n by induction, since the head is <b and the tail is <b^(n−1). Appending v to u gives value(u)+b^len(u)value(v); prove by induction on u. Thus a padded or clipped low prefix of length j evaluates to x mod b^j, and the discarded suffix to floor(x/b^j). For j=0 the prefix is empty. Padding is neutral because the appended list has zero value.

Each word has a unique 32-binary-digit expansion, including zero padding, because its value is <2^32. Flattening those consecutive blocks has identical integer value: the append equation places each subsequent block exactly 32 positions higher. Consequently, for j≥0, 0≤i<32,

    bit(value(xs),32j+i) = bit(padded(xs,j),i).

This includes any j beyond the source list: the padded selector and the mathematical bit both vanish. The identity is not based on a fixed host width for the natural. Conversely a finite collection of binary digits defines a unique natural by the same quotient/remainder argument, so agreement on all bits in a common finite width plus zero beyond it gives equality of the entire naturals.

**Lean locations:** `eval_word`, `euclid`, `evalBound`, `evalAppend`, `lowDropSplit`, `lowMod`, `unfoldValue`, `unfoldAt`, `flattenFacts`, `flatAt`, `wordBit`, `boundedExtensionality`.  
**Correspondence:** C L26–31 ideal padded limb and in-range bit selectors. A1's `a1_nat.c` L49–53 has a related bit selector with an extra access callback, L75–77 has padded limbs. This does not supply proof of the callback semantics for the 0248 model.

## 2. AND, OR, XOR: arbitrary and unequal word lengths

For each column the operand bits are in {0,1}. Their product, maximum and sum mod 2 give AND, OR and XOR, respectively (four input pairs). A local operation on two 32-bit words consists of these independent Boolean columns; it has 32 bits without inter-column or inter-word carry. Apply the selector theorem at every j and i. Result word j, with either input absent interpreted as zero, therefore gives the correct bits at 32j+i. The list of those words is exactly the mathematical bitwise result if all its omitted high columns are zero. This is true with a common padded count max(len xs,len ys) and also when a correct preceding measurement chooses fewer words.

If source widths are a,b≥1 (zero has width 1), then at i≥min(a,b) at least one bit is zero, so AND is zero. At i≥max(a,b) both bits are zero, so OR/XOR are zero. A top-down scan over this bounded range returns c=i+1 at the highest one, or c=1 if all scanned columns are zero. The scan leaves all columns at or above c zero and, when c>1, column c−1 one. For a finite natural these facts imply 2^(c−1)≤Z<2^c when c>1 and Z<2 when c=1. A positive result of width 1 is one; zero stays width one. Thus c is exact regardless of unequal operand lengths. OR has width max(a,b): if the width exceeds 1, a longer positive operand has its top bit one, and OR preserves it. If a=b>1 then AND retains that shared high one, and XOR cancels it, giving width ≤max(1,a−1); if a=b=1 both results still have width one. If a≠b, the taller top bit survives XOR. These are the width statements in BITWISE.md under "Meaning and construction"; none licenses skipping a required funded sizing pass.

The C loop uses K(c)=floor((c−1)/32)+1 words. Since c≤32K(c), no nonzero mathematical bit is discarded and all unused high bits of the last word are zero. If K(c)>1 the highest one at c−1 is in the last word since 32(K(c)−1)<c. If K(c)=1, zero is represented by [0] and positive results have a top one somewhere in that word. Actual storage and freshness remain separate premises.

**Lean locations:** `boolBound`, `combineAt`, `wordOpBit`, `emitColumn`, `emitAllBits`, `scanWidthZero`, `scanTop`, `capFacts`, `measuredBin`, `emittedValue`, `boundFromZero`, `measuredExactWidth`, `andNarrow`, `wideResultZero`, `equalWidthXorNarrow`.  
**Correspondence:** C L123–128 (three word ops), L131–141 (descending size scan with header zeros), L153–159 (fixed count loop), L161–169 (wrappers).

### Padding, trimming, and independent encodings
Appending high zeroes preserves value and every padded selector, by the append equation and selector recursion. Trimming removes only a trailing high zero suffix (at recursion return, retain every word before any nonzero highest word). The recursion either returns an empty list if all are zero, or the same low prefix through the last nonzero. In the former case convert to [0]; no digit of a positive result is lost. It preserves the word bound and gives a canonical list. This proof explains equivalent intermediate representations; 0248's exact final cap avoids a trim loop. Do not infer that a canonical C input can have redundant high words. 
**Lean:** `padValue`, `padAt`, `trimAuxValue`, `trimWords`, `trimCanonical`.

## 3. Left shift: whole words plus a residual shift, with carry

Let D=32q+r, 0≤r<32, F=2^r and H=2^(32−r), so F·H=B. The amount D is a natural, not necessarily representable by a machine word. The non-fill emission branch uses a representable D only after the exact size guard.

Split any source word x into x mod H and floor(x/H); then

    xF = ((x mod H)F) + B floor(x/H).

If x<B then floor(x/H)<F, and both the high residual and the low part are nonnegative. With carry h from the prior word (0≤h<F), the emitted digit is (x mod H)F+h. It is <B since (x mod H)F+h < ((x mod H)+1)F ≤ H F. The two fields are disjoint in binary: the first is a multiple of 2^r, while h<2^r. Thus OR in C equals ordinary addition, including the widened temporary, and the low-32-bit cast is precisely the remainder modulo B. At r=0 no previous high contribution survives (H=B and every word<B). This is not a request to perform a full-width shift; the C guard skips the complement expression.

Consider the recursion L(xs,h)=(low(x)+h)::L(tail,high(x)), with L([],h)=[h]. Its value equals F value(xs)+h. Induction: the tail by hypothesis has value F value(tail)+high(x); prepend low(x)+h and multiply the tail by B. Collect low(x)+B high(x)=F x, giving F(x+B value(tail))+h. Initial h=0. Prepending q zero words multiplies by B^q; therefore the whole candidate list has value X·B^q·F=X·2^D. It may include a redundant final zero carry, which is *mathematical* and not a final C word. At j<q the candidate selector returns zero; for j=q+k the recursion returns low(x_k) plus high(x_(k−1)) when k>0; k=0 uses zero carry. The same formula holds when the final incoming carry lies one word past input or later positions are padded. The C loop writes these coefficients only for j<K(c). Exact c suffices by the width argument below, so no nonzero coefficient is lost.

**Lean locations:** `factors`, `leftSplit`, `carryBound`, `leftCarry`, `leftValue`, `leftWords`, `leftAtHead`, `leftAtTail`, `leftAligned`, `leftShiftValue`, `leftShiftWords`, `leftLowDigit`, `leftIndexZero`, `leftIndexFirst`, `leftIndexCarry`, `joinColumns`, `orDisjointDigit`, `leftPlan`.  
**Correspondence:** C L83–102 (capacity, explicit zero fill, q/r split, per-word widened OR/cast). L56–67 supplies the appropriately sized plan only.

## 4. Right shift: whole words then exact division

Drop q low words; its value is floor(X/B^q) by the prefix equation. For that remaining list define

    R(x::xs) = (floor(x/F) + (padded(xs,0) mod F)H) :: R(xs)
    R([]) = [].

For x<B, floor(x/F)<H and (padded(xs,0) mod F)<F. Thus the digit <H·F=B. Its low part is less than H, and the high part is a multiple of H; OR is addition with no overlapping set positions. The widened upper term from the next word is truncated modulo B to exactly (next mod F)H. At r=0 F=1 and the high part vanishes, so R is the original remaining list; the guarded complement shift never executes.

Inductively prove value(xs)=F·value(R(xs)) + (head0(xs) mod F). Base zero. For cons, use x=F floor(x/F)+(x mod F) and substitute the tail equation. Because B=F H, the tail remainder multiplied by B is exactly the high term inside F times the reconstructed first digit. Regroup all terms, leaving only x mod F outside F times the result. This remainder is <F. Euclidean uniqueness makes value(R(xs))=floor(value(xs)/F). The quotient of a quotient by positive B^q then F is the quotient by B^q F: expand X=B^q Q+L and Q=F U+V with 0≤L<B^q, 0≤V<F; the combined remainder B^q V+L<B^q F. Hence output value is floor(X/2^D). The per-word formula is at index j of the rest list, equivalently j+q of original words. Missing high next words count as zero; the primary word is within the actual input *under the correct c and count premise*, proved below.

**Lean locations:** `rightRest`, `rightValueSplit`, `rightValue`, `rightWords`, `rightAt`, `rightAligned`, `dropValue`, `rightShiftValue`, `rightShiftWords`, `highBlock`, `rightIndexWord`, `rightPlan`.  
**Correspondence:** C L104–121, including zero-fill; L69–79 computes c and branch. No literal C object allocated by these mathematical recurrences.

## 5. Exact widths, size guards, and finite machine arithmetic

For positive X of width a, 2^(a−1)≤X<2^a. Multiply by 2^D to obtain corresponding powers with exponents a+D−1 and a+D, so left construction is a+D. For X=0, product is zero and its width is 1 regardless of D; a=1 includes both zero and one, so the C zero test matters. If D<a and X>0, divide by 2^D to get 2^(a−D−1)≤floor(X/2^D)<2^(a−D). If D≥a then quotient zero, width 1. For X=0 every right shift is zero, including the non-fill at D=0,a=1. Thus right c=max(1,a−D). The two positive-bound arguments preserve the exact cap and ensure no high truncated bit or last-word padding garbage. The last digit's canonicality follows as in section 2.

For a>0 with exact header width beta(a), a<2^beta(a). If amount width b>beta(a), b≥2: D≥2^(b−1)≥2^beta(a)>a. Right sizing can use this strict overshift header without reading amount bits, as C L70–73. Otherwise b≤beta(a)≤machine value width H_m and D≤2^b−1≤M=2^H_m−1. The decoder cannot return false under those premises. This is stronger than checking only the stored length.

For each descending input bit k∈{0,1} and prefix v≤M, 
    v ≤ floor((M−k)/2) iff 2v+k≤M.
(The use of floor is Euclidean division, k≤M.) Thus decoder guard L47 detects precisely whether the next prefix fits; once outside M, appending bits never decreases it and it cannot fit later. Prefix arithmetic is evaluated only while within M. A false decode result has no narrowed d. For positive left input, representability is D≤M−a equivalently a+D≤M. If D>M and X=0, zero sizing remains valid; a false positive-left result is a host limitation, not a Loom allowance decision. 
**Lean:** `prefixGuard`, `noRecoveryAfterOverflow`, `widthLeft`, `widthRight`, `shiftZeroLeft`, `shiftZeroRight`, `zeroWidth`, `overshift`, `headerOvershift`, `capAdequate`; whole-program C loop invariant and left-plan dispatch are hand proofs.

At C L16–24, positive c≤M gives 1≤K(c)≤c≤M, since floor((c−1)/32)≤c−1; exact capacity endpoint follows by dividing c−1 by 32. Guards K≤M/4 and K≤P/4 imply 4K≤M and 4K≤P (P=PTRDIFF_MAX). They are necessary byte extent constraints, not actual allocation or pointer-liveness evidence. The loop's increment reaches at most K≤M. 
For right non-fill, d=32q+r<a and c=a−d. j<K(c) implies 32j<c. Hence 32(q+j)=32q+32j<32q+c≤a. Therefore q+j<K(a) and primary read index k fits a canonical m=K(a)-word object. Also k+1≤m≤M so forming the guarded neighbor index cannot overflow. For left j≥q the subtraction is nonnegative; q+k=j<cap≤M and k−1 is used only for k>0. All missing limbs are handled by padded selector, not an invalid load. Shift counts r and complement 32−r are in 0..31 and 1..31 respectively; complement branch guarded by r>0. For any x<B and 0≤s≤31,
    x·2^s < B·2^31=2^63.
Nonoverlap established above implies widened OR equals sum. Even using the coarser bound on the other contribution (<B for either right/left low block), sum <2^63+B<2^64. Every value narrowed to uint32_t becomes its modulo B. Exact unsigned widths/possible integer promotions must still meet the C hypotheses in 0248 PROOF.md. These arithmetic bounds do not prove an actual compiler realizes the C model. 
**Lean:** `capFacts`, `capWithin`, `allocationGuard`, `capacityIndex`, `rightIndex`, `residualCounts`, `wideProduct`, `wideProduct63`, `leftOrSafe`. Corresponding right OR widened safety uses the same numeric lemma with residual 32−r and lower contribution <B, and the separate no-overlap proof. Pointer + extent, real C evaluation and guard dispatch are not certified by Lean.

## 6. Finite-set bridge 

Universe U_n={0,1,...,n−1}. A finite set S⊆U_n is encoded by E(S)=sum_{i∈S}2^i. Its ith bit equals membership, because the binary digits are the characteristic function (the unique base-2 expansion). Every x<2^n gives exactly one such S. Empty U_0 has the unique encoding 0; zero width as a logical natural remains 1, which is not a claim that the virtual universe has size 1. Use n as a universe bound, not a Loom natural's constructed width. Distinct fixed-universe sets differ at some position and therefore their encodings differ.

The four possible pairs of membership bits establish:
- E(S∩T)=AND(E(S),E(T)).
- E(S∪T)=OR(E(S),E(T)).
- E(S△T)=XOR(E(S),E(T)).
- E(S\T)=XOR(E(S),AND(E(S),E(T))) (equivalently s(1−t) columnwise). The difference is relative to a bounded universe, and never uses an ill-defined infinite natural complement.

Any finite vertex or edge index set can use an agreed injective indexing into U_n; set laws then transport to integer operations. No graph-parameter claim, performance, or new language primitive follows. 
**Lean:** `setBitsFacts`, `encodeBit`, `encodeReconstruct`, `boundedExtensionality`, `intersection`, `union`, `symmdiff`, `difference`, `differenceDigit`, `differenceValue`, `setCombineBound`. The n-bounded emission theorem `emittedValue` relates this bridge to the finite word array; exact width omission covered by `measuredBin`. 
