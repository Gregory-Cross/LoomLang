# Human reading of the proof

Standing: INFERENCE (mathematical reasoning) for the pure algorithm; PROPOSED formal scripts; Lean and native C NOT RUN. SOURCE: 0258 PROOF §§1–4 and supplied a1_nat.c lines 42–46,75–115. The digits are ordered from most significant to least; the input words from least significant to most.

## Value and split

B=2^32, R=10^9. Define (V([])=0, V(x::xs)=x+B V(xs)), with each word in [0,B). This is the little-endian convention recovered from the supplied candidate proof. The actual 0250 definitions were not in the sealed handoff.

**Division and quotient identity — divWordsSpec, quotientIsExact.** The empty list divides to an empty quotient and remainder zero. Inductively the higher words have quotient Qp and remainder r with (V(xs)=R V(Qp)+r) and (0≤r<R). On prepending the next lower word x, form (v=rB+x). The result prepends floor(v/R) to Qp and returns v mod R. By the division identity and distributivity:
```
V(x::xs) = x+B(R V(Qp)+r)
         = R(B V(Qp) + floor(v/R)) + v mod R.
```
The local inequality (v<(r+1)B≤RB) gives floor(v/R)<B, so the new quotient word fits. The quotient keeps exactly the old number of words. Division uniqueness follows because two different quotients differ by at least one R, which remainders in [0,R) cannot cancel.

**Decrease and trim — quotientDecreases, trimHighZero, wordsMagnitude.** Positive A falls strictly on division by R>1. Appending a high zero to a little-endian list does not change its value; removing only such zeros is therefore legitimate. Induction also gives V(xs)<B^len(xs), including the empty list. This matches the C active-count trim in value, not physical execution.

## Decimal digits and positions

**readAppend.** For MSF digits, reading a::b obeys the base-ten expansion. Appending a sequence b multiplies the preceding value by 10^len(b) before adding read(b); induction on the first list proves the statement.

**padSpec, paddedLength.** Exactly k lower digits are emitted by recursively writing floor(n/10) in k−1 positions and appending n mod 10. If n<10^k the quotient fits k−1 positions and the remainder is one digit. For k=0 the premise forces n=0. Thus padding the lower group to nine positions represents r exactly, including all leading zeros of that group.

**naturalDigitsSpec, highGroupLength.** For a remainder r<R, use one digit when r<10, otherwise recurse on floor(r/10) and append the final digit. In the latter case the quotient is positive, so the recursive head is nonzero. This gives the canonical top group in 1–9 positions, including one zero digit for original zero.

**encodeFuelSpec, enoughGroups, decimalReads, decimalCanonical, decimalZero.** The group emitter divides once. When the quotient is zero, print the remainder canonically. Otherwise the recursive quotient is positive and its canonical text is followed by exactly nine digits of the remainder. The append formula and quotient identity give R*value(q)+r, exactly the original value. A positive head from the quotient means lower zero groups never introduce a leading zero. There is sufficient finite recursion fuel: B≤R², hence V(xs)<B^len≤R^(2len); using 2len+1 groups is safe. More abstractly the inductive invariant is A<R^f, and one division establishes A/R<R^(f−1). No recursion budget proportional to the numerical value is needed.

A canonical zero must be [0], because a positive head contributes at least one positive power of ten. This rules out the empty string and any surplus zeroes.

**sameTextSameValue, asciiRead.** If two texts are equal, the reader gives equal values, and read-back identifies those values with the inputs. This does not imply equality of noncanonical word layouts. The optional ASCII realisation adds 48 to each digit, and subtracting 48 entry by entry returns the numerical digits; every byte lies in [48,57]. C's actual character alphabet is a separate host assumption.

## Length and an integer-only tight bound

For any valid list d of length L, induction gives read(d)<10^L, since its head digit <10 and its tail value <10^(L−1). A positive canonical list has read(d)≥10^(L−1). These two inequalities establish `canonicalLengthUpper` and `digitsLengthLower`: if X<10^k the positive canonical text has L≤k; if 10^k≤X, any digit list representing X has L≥k+1. Coarse independent bound: X<B^len≤10^(10len), so L≤max(1,10len).

**Power certificate.** Set S=2^96 and Q as in 0258. Use a pair of certified binary-exponentiation chains, with the uniform proof rule given in REPORT.md. The lower chain proves (2^S≤10^Q), the upper chain proves (10^{Q-1}≤2^S). Each step depends only on a previous symbolic premise and a small multiplication/power-of-two comparison. POWER-ROWS.json contains every premise; no huge power needs to be evaluated.

**Upper side — quotientUpperExponent, upperPower.** Write d0=floor(bQ/S), U=d0+1. Then bQ<US. Raising to the positive integer S:
```
(2^b)^S = (2^S)^b ≤ (10^Q)^b = 10^(bQ)
                         ≤ 10^(US) = (10^U)^S.
```
Positive exponentiation reflects order on naturals. For an exact positive bit width b, X<2^b≤10^U; hence L≤U. Zero has U(1)=1 and one digit.

**Lower side — quotientLowerExponent, lowerPower.** If U≤2 the exponent U−2 is the natural zero and the resulting inequality is immediate. Otherwise (d0≥2). Let k=b−1,p=Q−1. The product identity bQ=kp+k+p+1, the width constraint b<2^64, and the constant inequality k+p+1≤S yield
```
(d0−1)S+S = d0 S ≤ bQ = kp+k+p+1 ≤ kp+S,
(U−2)S = (d0−1)S ≤ (b−1)(Q−1).
```
Using the upper power certificate,
```
(10^(U−2))^S ≤ (10^(Q−1))^(b−1) ≤ (2^S)^(b−1)=(2^(b−1))^S.
```
Reflect order, then use 2^(b−1)≤X. The digit lower bound gives U−2+1≤L, implying U≤L+1. Together with the upper side and explicit zero case this proves tightLength. This avoids formalising real logarithms or sharing the earlier real-analysis bound as an axiom.

## Bounds needed by the C candidate

SOURCE: 0258 PROOF §§2–4, candidate lines identified therein; that candidate's source bytes are not a sealed input here. INFERENCE: each arithmetic obligation has a Nat theorem. The row theorem names are in DecimalText.lean.

| Obligation | Reason / theorem |
|---|---|
| v=rB+x, r<R,x<B | v<RB<2^62<2^64, quotient<B and remainder<R. The split preserves value. `divisionFits64`, `decimalSplitIdentity`, `radixProductFits64`. |
| a*q+old+carry | Each operand<B, so the sum ≤(B−1)^2+2(B−1)=B²−1. High and low halves each fit one word; Carry identity. `mulAddCarryBound`, `mulAddSplitFits`, `carrySplitIdentity`. |
| Q and bQ | Q<2^95<B³; b<2^64=B² implies bQ<B⁵=2^160. `qFits95`, `qFitsThreeWords`, `fiveWordProductFits`, `twoToFiveRadices`. |
| p4,p3 high assembly | lo+B·hi<B² for both word inputs; division of five-word value by S=B³ returns p3+Bp4, since the three lower words are a valid remainder <S. `assembleTwoWords`, `highTwoWords`. |
| U=floor(bQ/S)+1 | bQ<S·2^63 in the width range, hence U≤2^63 and positive. `sizeHelperFits64`. |
| 32*(n−1)+top | Top word width is at most 32 (or 1 for zero); the guard n−1≤(limit−top)/32 ensures the computation fits limit. `topWidthBound`, `bitCountGuard`. |
| scratch n*4, text U+1 | Guards imply requested byte counts ≤ limits. `scratchSizeGuard`, `textSizeGuard`. |
| --pos, NUL and final move | For d≤U and h<d already-emitted digits, pos=U−h≥1, so next offset pos−1<U. At end U−d≤1, cap−pos=d+1≤cap. `outputWriteGuard`, `finalMoveLength`. |

These are arithmetic, not a C operational semantics. Disjoint-shift/OR reasoning uses the usual unsigned-word interpretation, not an unsealed bitwise library. Actual ABI, allocation, extents, ownership and failed-call behavior require the source/host premise and independent integration check. The pure padded quotient model does not claim the C mutation count, memory consumption or timing.
