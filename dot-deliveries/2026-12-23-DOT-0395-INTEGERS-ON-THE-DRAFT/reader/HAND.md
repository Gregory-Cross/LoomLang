# 0395 independent signed-division reader
SOURCE: Card 0395 itself specifies nonnegative remainder for nonzero divisor and total zero-divisor output (0,a); bound earlier 0303 REPORT.md §1 and carrier/table specify P(u)=zrow.0(u)=u, N(u)=zrow.1(u)=−u−1, unique zero P(0). Its manifest and REPORT digest checked before mathematical use. Bound draft E4 text/EDITION.md rows 32–33 supplies natural divmod for positive divisor (and (0,x) on zero), not an adopted signed primitive; the card decides the signed rule. Natural-payload cases only, not arbitrary tag plus malformed payload. Same resolved zrow choice throughout. Digests in INPUTS.txt. No author's 0395 delivery consulted.

## Frozen twenty hand divisions 
Here Pk denotes P(k), Nk denotes N(k). The last two columns are the canonical register values (not just signs). Every nonzero divisor row uses the exact integer identity a=bq+r, 0≤r<|b|; b=0 returns q0 and the dividend even if negative.

| a | b | q | r | encoded q | encoded r |
|--:|--:|--:|--:|---|---|
|0|0|0|0|P0|P0|
|7|0|0|7|P0|P7|
|−7|0|0|−7|P0|N6|
|0|3|0|0|P0|P0|
|0|−3|0|0|P0|P0|
|7|3|2|1|P2|P1|
|7|−3|−2|1|N1|P1|
|−7|3|−3|2|N2|P2|
|−7|−3|3|2|P3|P2|
|6|3|2|0|P2|P0|
|6|−3|−2|0|N1|P0|
|−6|3|−2|0|N1|P0|
|−6|−3|2|0|P2|P0|
|2|5|0|2|P0|P2|
|2|−5|0|2|P0|P2|
|−2|5|−1|3|N0|P3|
|−2|−5|1|3|P1|P3|
|−1|1|−1|0|N0|P0|
|−1|−1|1|0|P1|P0|
|1|−1|−1|0|N0|P0|

The −7/0 row exposes the specific exception to nonnegative remainder; requiring both conventions for every divisor is inconsistent. Positive 2 divided by negative 5 must not make an apparent negative zero (N(0) is −1, not zero). For negative divisor, usual floor quotient is not the same as signed Euclidean quotient: 7/(−3) here gives q=−2 and r=1, not q=−3 and r=−2. Negative over positive −7/3 uses floor −3, not truncate −2.

## Independent rebuilt quotient function: divide the stored negative payload
PROPOSED alternative to dividing |a| then testing remainder=0 to adjust: use stored payload of a directly. For b=P(d), d>0, let D=d and D−1=d−1; for b=N(v), let D=v+1 and D−1=v. Divisor P(0) immediately returns P(0),a.

- a=P(u): perform one natural divmod(u,D)=(k,s). If b positive, q=P(k); if b negative, q=P(0) when k=0, otherwise q=N(k−1). Return r=P(s).
- a=N(u): perform natural divmod(u,D)=(k,s). If b positive q=N(k); if b negative q=P(k+1). In both, r=P((D−1)−s).

Proof: negative a equals −u−1=−Dk−s−1=−D(k+1)+(D−1−s). For positive b, N(k) decodes to −(k+1), and b<0 gives q=k+1. All branches avoid negative natural arguments: k−1 only on positive k, D−1≥s from natural divmod. No test whether s=0 is needed in the negative-dividend branch, including exact division of a; e.g. N(5)=−6 divided by P(3) computes 5=3·1+2, N(1)=−2, r=P(3−1−2)=0. For a=P(u), u=Dk+s establishes either q=k or q=−k with the same remainder. For nonzero b, uniqueness follows because b(q−q′)=r′−r has absolute value <|b|, so both are zero. For b=0 the separately fixed pair is unique by definition.

Canonical preservation: both row constructors take natural payloads, disjoint carrier ranges; P(0) forced for zero, N(v) always strictly negative. Thus unique encoded result, no normalization pass. A malformed payload outside the specified carrier must not be interpreted as an integer. Possible wrinkle: the built-in representation may choose a different physical layout, but the mathematical two-row carrier and exact output rule stay the same. Width/cell quote depends on the proposed built-in representation and chosen event contract; do not claim this library branch diagram as an adopted E4 cost.

This alternative removes magnitude conversion (+1) on every negative dividend and eliminates the remainder-zero branch; for negative b the stored divisor payload is already D−1. It still pays a natural divisor +1 when b negative, a natural subtraction for r, and possible q+1 when both signs negative. Whether it is cheaper at given widths needs actual metered graph comparison (especially changes to the natural divmod widths on u vs u+1), not a blanket work winner. It creates a useful competing implementation for future comparisons.

## Test freeze
Before running the attached plain Python model, expect twenty frozen rows above exact including encoded outputs, plus all 4,225 (a,b) ordered pairs in [-32,32]^2 satisfy exact identity/range or zero convention and match independent floor-of-a/|b| then multiply quotient sign by sign(b). This is pure mathematical host model only, not a Loom evaluator, not proposed reference tariff, not native acceptance. Child cap 1 GiB address space; no network. NOT RUN: compiler, Loom graph construction, actual E4 price, author delivery comparisons until explicitly shared.
