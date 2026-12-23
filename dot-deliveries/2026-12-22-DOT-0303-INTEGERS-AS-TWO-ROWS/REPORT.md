# 0303 — Integer library in E3, two rows of naturals

**PARTIAL, author evidence; full native correctness panel PASS.** Complete candidate E3 library, exact mathematical proof and width-recursive prices; all 1,270 value and price predictions agree in two independent desk calculations and in actual reference runs on Linux by Dot. All 27 extra native controls passed. The division checker is sound and complete on the checked integer carrier, and is proved strictly cheaper than division on the infinite family (a=b>0); it is **not universally cheaper**, particularly at divisor zero and small quotients. The remaining limitation is the unconditional cheaper-checker request, shown impossible on the zero-divisor family under this interface. No installed/accepted run, edition adoption, or independent external review claimed.

## 1. Source and scope

SOURCE: 35 listed public input byte streams were obtained from the Git objects at LoomLang base `724fd4f12a90571677c37e7b324894c4d02a4260` and prior Dot author branch at `215c78f160533fabd2a12a892bfc7c5932b2d6a1`, including the explicitly added 0308 authorized inputs. INPUT_BINDINGS.json records exact commit and hash bindings, HASHES.txt verifies every SHA-256 before use. No extra repository source used for the mathematics or model. The workshop is the separately authorized run tool. The relevant standing source is `compiler/m2/editions/E3/EDITION.md` §§a–c/f, `REFERENCE.md`, `reference/ocaml/PROGRAM-INPUT.md` §E3 case analysis/rules, `docs/spec/evaluator/{MATCH,CASE,SUB,COMPARE}.md`, and the earlier 0260 REPORT.md, price_formula.py and RUNS csv files in its delivery. Older trial-domain restrictions in CASE and MATCH are not silently applied to E3: the edition explicitly allows case contribution one and the a3b-pair structural first-match/analysis rules.

SOURCE (card 0303): the two-row representation, unique zero and zero-divisor convention are owner decisions. The usual Euclidean condition with nonnegative remainder is meaningful for **nonzero** divisor. For divisor zero the specific convention ((0,a)) takes precedence; a negative dividend at zero has a negative returned second component. Requiring nonnegative remainder there as well would contradict that explicit convention. This is the one scope exception, not a hidden rounding change. Size here means the **natural** magnitude (|a|), not its bit-width, and differs from the old signed abs result. Conversion from a natural is explicit.

PROPOSED: a3b-pair library `PROGRAM.json`, finite set of 23 definitions and 17 ordered checker heads. This uses only source-level naturals, exact Add, truncated Sub, Compare, Get, local/literal, case/tuple formation, call, let and first-match/analysis. No MUL/DIVMOD primitive, loops, shifts, host arithmetic or new tariff at execution. All actual E3 values are existing kinds.

### The carrier and its identity

Let (P(u)=\mathrm{zrow}.0(u)) and (N(u)=\mathrm{zrow}.1(u)) for (u\in\mathbb{N}). Decode (P(u)\mapsto u), (N(u)\mapsto -u-1). The rows partition ℤ into nonnegative and strictly negative parts. For each integer the row and its payload are forced: (u=z) at (z≥0), (u=-z-1) at (z<0). Conversely all such case values decode to integers. The maps are mutual inverses. E3-c's tag plus payload durable key and exact natural digits give one content key per decoded integer within the same resolved choice. (P(0)) is the only zero; (N(0)=-1), not another zero. This removes the prior 0260 canonical-negative-zero normalization premise and its pack penalty.

The **carrier is the natural-payload cases**, not every arbitrary evaluator value whose outer tag happens to be zrow. The evaluator choice declaration by itself is not a sort checker for payloads. PROPOSED: a theory-level checked input/result contract must enforce this domain; native start documents seed exactly canonical natural-payload cases. No type checking promise asserted for arbitrary malformed payloads. All proofs and results below use this domain. The checker never accepts an invalid quotient/remainder in this domain; no blanket malformed-input admission claim.

## 2. Exact source operations and proofs

Notation in the table: (x,y) are natural row payloads, (M(x,y)=x y) is the defined natural multiplication helper below, (x⊖y=\max(x-y,0)) is E3 Sub, (\mathrm{cmp}_N) is E3 natural Compare returning order ordinals 0/1/2. All mathematical subtraction in a branch is written only after its nonnegativity premise is proved.

| Operation | Inputs | Candidate result and reason |
|---|---|---|
| fromnat | natural x | P(x), explicit embedding. |
| neg | P(0) | P(0), zero remains unique. |
| neg | P(x), x>0 | N(x⊖1), decodes −((x−1)+1)=−x. |
| neg | N(x) | P(x+1), additive inverse of −x−1. |
| size | P(x) or N(x) | x or x+1, the respective absolute magnitude, returned as natural. |
| add | P(x),P(y) | P(x+y), exact sum. |
| add | N(x),N(y) | N(x+y+1), decoded −x−y−2. |
| add | P(x),N(y) | if x>y, P((x⊖y)⊖1); else N(y⊖x). First case equals x−y−1≥0, second −(y−x)−1=x−y−1<0. |
| add | N(x),P(y) | same mixed helper with y,x swapped; commutativity of ℤ addition. |
| sub | P(x),P(y) | if x<y, N((y⊖x)⊖1); else P(x⊖y); decodes x−y. |
| sub | N(x),N(y) | same positive-row difference helper with y,x swapped, since decoded difference y−x. |
| sub | P(x),N(y) | P(x+y+1), exact x−(−y−1). |
| sub | N(x),P(y) | N(x+y), exact −x−1−y. |
| cmp | P(x),P(y) | cmp_N(x,y). |
| cmp | N(x),N(y) | cmp_N(y,x), reverse order. |
| cmp | N(x),P(y) | order.0(empty), negative < nonnegative. |
| cmp | P(x),N(y) | order.2(empty), nonnegative > negative. |
| mul | P(x),P(y) | P(M(x,y)). |
| mul | N(x),N(y) | P(M(x+1,y+1)), product of negatives. |
| mul | P(x),N(y) | if x=0 return P(0); else N(M(x,y+1)⊖1); product −x(y+1) and natural M≥1. |
| mul | N(x),P(y) | same mixed helper with y,x swapped. |

All cases are disjoint, cover the two rows, and retain canonical natural payloads. Compare's mixed results form the same order case as E3 Compare, not a claim that structural order of integer case keys is numeric order. The actual source graph in PROGRAM.json contains those conditional branches and the named helpers; library.py constructs its exact resolved site trees. There is no implicit normalizer.

### Efficient natural multiplication and division

0260's source helper subtracts one multiplier or one divisor per iteration. That does not support 40-digit numbers practically. PROPOSED: use one natural `ladder(n,d,w)` helper instead, where d>0 is a step and w is the corresponding weight:
```
if d > n: return tuple(0,n)
t = ladder(n, d+d, w+w)
r = get(t,1)
if d > r: return t
else return tuple(get(t,0)+w, sub(r,d))
```
Proof for all n,d,w naturals and d>0: the result is precisely ((w\lfloor n/d\rfloor,n\bmod d)). Base n<d gives quotient 0 and remainder n. Recursive call returns (2wQ, R) with (n=(2d)Q+R), (0≤R<2d). If (R<d), then floor(n/d)=2Q and r=R. Otherwise (R=d+r) with (0≤r<d), quotient (2Q+1) and weighted value (2wQ+w). All choices are exact; no natural truncation corrupts a result. Each descent doubles positive d, eventually d>n, so recursion terminates and depth is 1 when n<d, otherwise ⌊log₂(n/d)⌋+2. Since natural bit widths grow with intermediate doubling, O(log quotient) source levels is not O(log quotient) bit-work units. 

For natural multiplication (M(a,b)), shortcut a=0 or b=0 to natural zero; otherwise `get(ladder(b,1,a),0)` gives (a\lfloor b/1\rfloor=ab). For natural positive division, `ladder(A,D,1)` gives Q,R satisfying (A=DQ+R), (0≤R<D), with D positive. This is source-level recursion with exact Add/Sub/Compare only. It uses no natural literal wider than the supplied catalogue entries except computed exact values.

### Signed divmod (all four sign combinations and zero)

For (b\ne0), set (A=|a|), (D=|b|>0), (A=DQ+R) from the ladder. Write (-Q) canonically as P(0) for Q=0 or N(Q−1) otherwise; (-(Q+1)) is directly N(Q). In all cases form the ordered returned pair (quotient case, remainder case), except the special zero divisor second field may be negative.

| Dividend | Divisor | q | r | Check |
|---|---|---|---|---|
| a≥0 | b>0 | Q | R | QD+R=A=a. |
| a≥0 | b<0 | −Q | R | (−Q)(−D)+R=A=a. |
| a<0 | b>0 | −Q if R=0; −Q−1 if R>0 | 0 or D−R | If R>0, (−Q−1)D+(D−R)=−DQ−R=−A=a. |
| a<0 | b<0 | Q if R=0; Q+1 if R>0 | 0 or D−R | If R>0, (Q+1)(−D)+(D−R)=−DQ−R=a. |
| any | b=0 | 0 | a | Explicit total zero-divisor convention; no nonnegative remainder constraint in this exceptional branch. |

The adjusted remainder for R>0 is strictly between 0 and D; the unadjusted remainder already lies in [0,D). If (a=q b+r=q' b+r') and (0≤r,r'<D), then (b(q-q')=r'-r) whose absolute value is less than D=|b|. Only the zero multiple fits, so r=r', then because b≠0, q=q'. Thus quotient and remainder uniquely satisfy the Euclidean condition; no floor/truncation ambiguity for negative divisors. The zero-divisor convention separately makes q,r unique by definition.

All possible natural subtraction sites in the candidate, exhaustively by helper:
- neg(P(x)) computes x⊖1 only with x>0; may be zero at x=1 (then N(0)=−1).
- mixed(x,y): greater arm uses x⊖y≥1, then subtracts 1 (possible zero); other arm y⊖x≥0 (possible zero when equal, then N(0)).
- diff(x,y): less arm uses y⊖x≥1, subtracts 1 (possible zero); other arm x⊖y≥0, including equality.
- mulmix: x>0 and y+1>0, M≥1; M⊖1 may yield zero but never wraps a negative product.
- ladder: r⊖d only when d≤r<2d, may equal 0; returns exact residue.
- packneg: Q⊖1 only when Q>0; Q=1 yields N(0) as desired.
- divnp/divnn adjusted arms: D⊖R only when 0<R<D, so strictly positive. No subtraction in unadjusted arms, nonzero adjustment never loses information. In all cases zero is the mathematically correct result, not an accidental saturated negative number. The verifier itself uses only bounded comparisons, Add and multiplication helper (whose only subtraction is the proved ladder sub).

## 3. Division certificate verifier

PROPOSED. Claim consists of four canonical integers a,b,q,r. `check` is an E3 definition with the Cartesian product of four zrow-tag patterns (16 heads; each payload binds once) followed by an all-variable rejecting head. MATCH.md and E3-c: first complete head is selected structurally after the ordinary call payment. Since rows are disjoint, exactly one of the 16 matches a well-formed tuple, no dependence on written priority there. Head inspection has no separate tariff. Result is natural 1 for acceptance and 0 for refusal.

- b=0: check q tag is P and its payload is 0; r tag and payload equal a's tag and payload. No other claim accepted.
- b≠0: require r tag P and natural payload (R'<D=|b|). If a≥0, product q*b must be nonnegative, allowing q=0 even with b<0. Both signs of nonzero q are checked directly from the rows. Verify (A=D|q|+R'). If a<0, product must be strictly negative: require opposite signs and verify (D|q|=A+R'); q=0 cannot pass since A>0. These equations are exactly the signed integer equality (a=qb+r). No quotient computation or source division is invoked by the verifier; for q=0/1 the equation is checked directly without natural multiplication. Otherwise compute an exact product with the proved natural ladder. The proof of uniqueness above gives soundness *and completeness*: every valid claim returns 1; every invalid claim on this carrier returns 0. Invalid range cannot be excused by equality alone.

Two checker versions are retained: original `library_v1.py` direct equation after ordinary row/size calls (model only), and final `library.py` structural tag dispatch with q=0/1 fast paths. Both kept the full equality and range checks; the revision was separately frozen after the first failed cost target and reran the same tests. No alternative measurement was selected to hide unfavorable results. The exact native panel uses only final v2.

**Price result, not a universal promise.** A verifier can be more expensive on very cheap division (notably b=0): the divider merely forms the known-result pair, verifier must inspect the claimed fields. The first checker cost more W on 169/169 small valid claims and 20/28 long claims. Revised checker reduced W versus v1 on 145/169 small, 21/28 long; in 36 small and 8 long cases it beats the divider strictly on both W and C. Small W cheaper/equal/more: 36/13/120; long: 13/1/14. Thus a universally cheaper verifier is **not delivered**. Every count and actual W,C pair is in PRICE-COMPARISON.json. All 45 invalid claims (including negative and out-of-range remainder; wrong q, wrong r, zero convention faults, and equation-only near misses) reject in the frozen model. No claim that malformed raw values may bypass the carrier contract.

**Why a universal strict W saving is impossible for this E3 source interface (INFERENCE, bounded to the specified forms).** At divisor zero, the supplied divider's formula is constant (51,7) for any integer a: all sign/magnitude data are already inside the obtained case a, the divisor-zero comparison has one-bit operands, and only the zero case and returned pair are formed. Consider a=P(H), b=P(0), q=P(0), r=P(H) versus r=P(H+1), with H,H+1 distinct naturals of the same width greater than 51. The former must return checker acceptance 1, the latter 0. On the correct input a universally cheaper checker would return 1 with W<51. There is no source-level reference identity equality or repeated-variable equality pattern in E3. Local/literal reads, case tag selection, tuple field selection, first-match constructor heads and ordinary calls cannot distinguish these two natural payloads by content. Tuple/case wrapping, interning and aliasing do not supply a numeric observation; case tags agree. Every operation capable of numeric discrimination of such an obtained wide natural (Compare, Add, Sub, or a Get index/other kind check on the wide natural) charges work depending on its width, exceeding the available bound. Any paid construction that takes this natural directly also charges width; wrapping its already-held case need not expose its digits. Inductively the smaller paid computation must make the same control choices on the two starts until such a width-priced use. Returning the canonical accept/reject bit thus cannot distinguish them within a uniformly strictly smaller grant. A new identity/equality primitive or external trusted inspection of private records would change the interface and is not licensed here. Hence a universal strict W improvement including b=0 is not only unobserved: it cannot hold for ordinary E3 source-level Boolean verification with this divider. The natural mathematical certificate remains valuable on expensive regimes.

Nevertheless an infinite family **provably** gives a strict two-axis saving: a=b=n>0, q=1,r=0. Use the price notation of §4, (h=β(n)), (R=(1,0)). Expanding the written source recurrences gives the following exact pairs including wrapper charges:
```
D(n,n)=62R+K(n,0)+2K(n,n)+K(2n,n)
        +A(n,n)+A(1,1)+A(0,1)+S(n,n)
        +T(1,h)+2T(1,1)+F(1)+F(0)
V(n,n,1,0)=43R+2K(n,0)+K(1,0)+K(1,1)+K(n,n)+A(n,0).
```
Construction difference is exactly 16 cells ((h+26) versus (h+10)). Work: (K(n,n)≥K(n,0)) and (A(n,n)≥A(n,0)) by nondecreasing widths and equal-width compare allowance; each (K(1,0),K(1,1),A(1,1),A(0,1)) has W=24, so these two pairs cancel in the lower bound. Fixed positive 19R difference remains, plus all nonnegative residual terms (including S, tuple forms and case forms). Therefore D_W>V_W and D_C>V_C for every n>0. The supplied formulas were also checked on n=1,2,3,6,17 and a 40-digit natural. This supplies a genuine cheap certificate regime without misrepresenting the many exceptions. Candidate future improvement: select a direct product-equality proof with a stronger source-level checker or licensed multiplication primitive; a universal cheap-check claim needs a clearly stated cost model (an inequality like the cover of this regime, not a timing anecdote).

## 4. Exact prices and comparison with 0260

SOURCE E3-b: write (β(x)=\max(1,\operatorname{bitlength}x)), (a=β(x),b=β(y),m=\max(a,b),p=β(2(a+b+2))). Write pair addition componentwise, and denote one literal/read/call/entry by (R=(1,0)). On the normal funded path the operative costs are:
```
A(x,y)=(a+b+3(m+1)+4p, β(x+y))
S(x,y)=(a+b+a+4p+2(m+1), β(max(x−y,0)))
K(x,y)=(a+b+4+4p+2m[a=b], 2)
F(x)=(β(x)+2,2)      -- form a case on natural x
T(u,v)=(u+v+3,3)    -- form a two-tuple with contributions u,v
G(i)=(2+β(i),0)     -- inside get, operands paid separately
case of empty tuple: (3,2)
```
All children are obtained left to right, separately paid, and every occurrence pays even if content already exists. Structural let/analysis/matcher/return adds no price. Tuple/case argument contribution of a compound is 1. These formulas use widths and *exact result width* where arithmetic constructs a natural. Branch choice and result width generally cannot be deduced from two input widths alone: e.g. equal-width natural operands can cancel or not; old and new integer values also may have different representation payload widths. Do not claim a width-only single integer-operation tariff absent a descriptor.

The complete executable closed recurrences are `formulas.py`. They are independently written mathematical arithmetic (including an external exact quotient formula in the **price model only**), not a traversal of PROGRAM.json. The graph-model interpreter in library.py instead executes each actual source site, counts payments and produces the result; each of 1,270 exact price comparisons matched. In the recurrences, body prices exclude the wrapper. Wrapper overheads are 4R for fromnat/neg/size, 13R for binary arithmetic, 25R for check (four Get arguments cost 5+5+6+6; entry/analysis subject/call add 3R). The following expresses the branch recurrences explicitly (B_f denotes body price, all F,T,A,S,K as above):

| Body | exact formula or recurrence, excluding wrapper |
|---|---|
| fromnat(x) | R+F(x) |
| neg(a) | N(x): 3R+A(x,1)+F(x+1). P(x): R+B_packneg(x). |
| packneg(x) | x=0: 3R+K(x,0)+F(0). x>0: 4R+K(x,0)+S(x,1)+F(x−1). |
| size(a) | P(x):2R; N(x):3R+A(x,1). |
| mixed(x,y) | x>y: 5R+K(x,y)+S(x,y)+S(x−y,1)+F(x−y−1); else 4R+K(x,y)+S(y,x)+F(y−x). |
| diff(x,y) | x<y: 5R+K(x,y)+S(y,x)+S(y−x,1)+F(y−x−1); else 4R+K(x,y)+S(x,y)+F(x−y). |
| add(a,b) | PP:4R+A(x,y)+F(x+y); NN:5R+A(x,y)+A(x+y,1)+F(x+y+1); mixed:5R+B_mixed with PP payload first. |
| sub(a,b) | PP or NN:5R+B_diff on ordered or reversed payloads; PN:5R+A(x,y)+A(x+y,1)+F(x+y+1); NP:4R+A(x,y)+F(x+y). |
| cmp(a,b) | PP/NN:4R+K(x,y) or K(y,x); mixed:3R+(3,2). |
| ladder(n,d,w) | Start (2R+K(d,n)). If d>n append (2R+T(1,β(n))). Else let (j,r=\mathrm{divmod}(n,2d), z=2wj). Append (13R+A(d,d)+A(w,w)+B_{ladder}(n,2d,2w)+K(d,r)). If d>r append R; else append (8R+A(z,w)+S(r,d)+T(β(z+w),β(r-d))). |
| nmul(a,b) | (2R+K(a,0)); if a=0 append R. Else append (2R+K(b,0)); if b=0 append R. Else append (8R+B_{ladder}(b,1,a)). |
| mulmix(x,y) | (2R+K(x,0)); if x=0 append R+F(0), else (5R+A(y,1)+B_{nmul}(x,y+1)+S(x(y+1),1)+F(x(y+1)-1)). |
| mul(a,b) | PP:5R+B_nmul(x,y)+F(xy); NN:7R+A(x,1)+A(y,1)+B_nmul(x+1,y+1)+F((x+1)(y+1)); mixed:5R+B_mulmix ordered with P-payload first. |
| div(a,b) | 2R row dispatch; if b=P(y) extra 2R+K(y,0). If y=0 append 2R+F(0)+T(1,1). Else append the magnitude expressions (R for P, 2R+A(x,1) for N), (14R) for P dividend or (15R) for N dividend, (B_{ladder}(|a|,|b|,1)), and the corresponding output body below. |
| divpp(q,r) | 2R+F(q)+F(r)+T(1,1). |
| divpn(q,r) | 3R+B_packneg(q)+F(r)+T(1,1). |
| divnp(q,r,d) | 2R+K(r,0); if r=0 append B_divpn(q,0); else 3R+F(q)+S(d,r)+F(d-r)+T(1,1). |
| divnn(q,r,d) | 2R+K(r,0); if r=0 append B_divpp(q,0); else 4R+A(q,1)+F(q+1)+S(d,r)+F(d-r)+T(1,1). |

For the verifier the full branch equations in formulas.py `check,checkpos,checkneg` specify every accepted and rejected path exactly, including q=0, q=1, sign mismatch, zero divisor, remainder test and each form. They use the same primitive width functions, componentwise addition, and ladder recurrences. To give the crucial subroutine explicitly: let (V_+(A,D,Q,R')) start (2R+K(Q,0)); when Q=0 append (3R+K(A,R')). Else append (2R+K(Q,1)); Q=1 appends (4R+A(D,R')+K(A,D+R')); otherwise append (6R+B_{nmul}(D,Q)+A(DQ,R')+K(A,DQ+R')). For (V_-), Q=0 appends R (reject), Q=1 appends (4R+A(A,R')+K(D,A+R')), otherwise (6R+B_{nmul}(D,Q)+A(A,R')+K(DQ,A+R')), using the same two initial comparisons. The rule-dispatch body prices add the b=0 test only on P-divisor, the exact natural magnitude expressions, the R'<D comparison and selected call argument costs (complete formula provided in code, checked on every control). This is a price **recurrence on widths of all reached operands**; no dependence on physical runtime.

### Beside 0260, exact historical body prices

SOURCE: 0260 REPORT §4.1 and authorized historical `price_formula.py`. For old sign tag ((s,|x|)) the same row functions A/S/K/F/T were used, with 4R unary, 13R binary wrapper. Old pack rechecks magnitude zero (2R+K(m,0)) and, for nonzero m, sign (2R+K(s,0)), then R+F(m). For old neg on nonnegative x pay 4R+B_pack(1,|x|), on negative 2R+F(|x|). Old abs returns a *signed* P(|x|), body 2R+F(|x|), so compare it to new natural size cautiously.
- Old zadd body 17R+B_sum_parts. sum_parts compares signs (2R+K); same sign → 6R+(2R+A)+B_pack; unequal compares magnitudes (2R+K), equal → R+F(0), unequal → 2R+(2R+S)+B_pack with winning sign. New branches avoid repeated extraction/pack.
- Old zsub body 4R+B_neg(y)+B_zadd(x,−y); new direct four-row subtraction.
- Old zcmp body 17R+B_cmpparts; compare signs, then either R+(3,2) mixed or compare sign to zero and ordered magnitudes (each 2R+K). New uses two row analyses directly.
- Old natural multiplication (B_{oldmul}(a,b,c)) first 2R+K(b,0); b=0 append R; otherwise append (6R+S(b,1)+A(c,a)+B_{oldmul}(a,b-1,c+a)). Old zmul body 20R+B_sgnprod+B_oldmul(|a|,|b|,0)+B_pack(sign,|ab|), where B_sgnprod=3R+K(sign_a,sign_b). New logarithmic-level ladder is more expensive on many tiny multipliers, bounded for large inputs instead of repeated decrement.
- Old natural division (B_{olddiv}(n,d,q)) first 2R+K(n,d). If n<d append 2R+T(β(q),β(n)); n=d append 3R+A(q,1)+T(β(q+1),1). If n>d append (6R+S(n,d)+A(q,1)+B_{olddiv}(n-d,d,q+1)). Old signed zdiv has 4R+2R+K(d,0) then either 2R+F(0)+T(1,1) at zero, or the exact 36R overhead from the old `price_formula.py:zdiv` overhead: (R(4+7+4+9+1+10+1)=36R), plus B_olddiv+B_sgnprod+B_fixdiv. B_fixdiv checks signs and remainder-zero then calls B_pack, adds quotient and subtracts remainder in negative-adjusted branch; complete prior source is bound and its RUNS.csv rows used directly. New has direct row dispatch and the ladder instead of subtracting divisor repeatedly. The historical zero convention and Euclidean identity remain unchanged.
- From-natural was an explicit sign construction in 0260 mathematical proposal, not a standalone measured 0260 operation; no invented prior row.

The frozen small panel provides a same-input price comparison. These differences are not representation-only savings: the new source algorithm and dispatch differ, and size has changed result presentation. Totals over the identical domain:
| op | starts | 0260 total W,C | 0303 total W,C | 0303 W less/equal/more |
|---|---:|---:|---:|---|
| neg | 13 | [490, 52] | [661, 66] | [4, 0, 9] |
| size | 13 | [133, 26] | [252, 14] | [7, 0, 6] |
| add | 169 | [26922, 1879] | [13769, 1087] | [157, 0, 12] |
| sub | 169 | [33292, 2555] | [13847, 1097] | [169, 0, 0] |
| cmp | 169 | [14480, 846] | [5273, 338] | [169, 0, 0] |
| mul | 169 | [74673, 5378] | [91218, 7816] | [36, 0, 133] |
| div | 169 | [51983, 4397] | [51169, 4747] | [96, 0, 73] |

## 5. Frozen panel and reproducible starts

The program graph is compact; repeat documents are represented by a lossless generator to avoid duplicating the identical graph hundreds of times. Each of the 1,270 main start documents is concretely determined by PROGRAM.json, library.py `make_start` and PREDICTIONS-*.jsonl: operation, full integer inputs, key, exact W/C grant, byte length and SHA-256 of the complete UTF-8 JSON including final LF. Nine ordinary complete example documents (one per operation) are EXAMPLE-*.json. All rows can be regenerated individually or fed directly as bytes. No opaque random generation or unspecified context. The descriptor label K0/H0 and a3b-pair follow the E3-a candidate envelope; actual workshop binary is independently bound in the native log. The source itself is not installed by this delivery. Row payload digit widths and physical tool capacity are separate from the design proof.

Panel: all 169 ordered pairs from −6..6 for each of add, sub, cmp, mul, div; 7 from-natural starts (0..6), 13 negate, 13 size; 169 valid small division certificates. Large pool: 28 signed pairs spanning both 40-digit operands, one short operand, 20-digit divisor with 40-digit dividend, equality/cancellation and zero in each place, with all four sign combinations whenever signs are nonzero. 28 each for the five binary operations plus check, and 10 long unary/natural conversion cases. 45 invalid certificate controls. Total 1,270. Exact model and independent recurrence agree on value and pair for all; static graph audit covers 23 definitions, 79 analyses, 17 checker rule heads, 130 call positions, no B14 live analysis in primitive operand. The modeled event count is 144,012, max 2,873 per case, below frozen 120,000 cap. The small model old/new differences are from authoritative prior delivered CSVs, not a native replay of old 0260.

Controls: one-short W and, if construction positive, one-short C grants for the first representative of each operation; fresh linked-exact controls select the top entry event and expect its debit (1,0) and availability immediately after it, (W−1,C). These are frozen in CONTROL-PREDICTIONS.jsonl; the linked-exact availability clarification was made before running. Native runner expects ordinary result natural JSON numbers or full compound text (normalizes only separator spaces for semantic comparison); no assertion of byte-identical native record streams without an independently frozen byte oracle. Paid counts, both debit axes and cumulative pair checked against model; a failed or incomplete capture is not a pass.

## 6. Native run status

**RUN ON LINUX BY DOT — 1,297/1,297 frozen purchases passed.** Two additional smoke purchases also passed. For all 1,270 main starts the actual reference returned the predicted value, both exact debit totals, and the exact paid Commit count; the full 18 one-short-axis controls returned the predicted stop and paid prefix; all 9 linked-exact entry samples matched debit and availability. No pre-entry refusal, timeout, fatal exit, storage cap, parse error, nonzero diagnostic, unexpected outcome or missing start. Independent ledger reconciliation matched all 1,297 required (key,observer) identities; zero pending. Native output totaled 648,604,889 bytes across the reconciled captures (not retained wholesale); largest capture 16,906,584 bytes, below the 64 MiB per-stream cap. Sum of paid Commit counts across the panel 144,863; total child capture+parse elapsed 46.513 s, excluding time waiting for shared lock. This is not a benchmark of the mathematical work units or a claim of a speedup over 0260 on a native image.

**Exact build identity and limitations.** Coordinator verified rebuilt 0302 workshop on Linux x86_64, glibc 2.41, GCC 14.2.0, Python 3.12.16, OCaml 4.14.1, GNU m4 1.4.19, GMP 6.3.0 configured --disable-assembly, Zarith 1.13. The public reference/ocaml tree exactly matches the 0302 bound tree 22ea2be9752edd2053461e4f10e01fb579fc0141; all 18 staged regular source locks match. Linux compatibility module supplies List.find_index and List.filter_mapi and retains prior module link order; no repository source edits. The run binary SHA-256 (recomputed by both smoke and full runner) is c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. It matches the earlier workshop ELF, though the local toolchain was rebuilt. No owner-PC run, accepted build or Windows installation. The source theorem and native output comparison are separate; no independent external review or actual compiled C correspondence asserted.

**Selected real projections:** 
- 0074-div: a=−6, b=0 returned ⟨zrow.0(0),zrow.1(5)⟩ = (0,−6), paid (51,7).
- 1110-div: a=−1123456789012345678901234567890123456789, b=17 returned quotient −66085693471314451700072621640595497459 and remainder 14, paid (225645,29194). The negative row holds one less than the quotient magnitude. 
- 1061-mul: the two negative 40-digit operands in the frozen panel returned nonnegative 2233043741248132906237296143834977899704487120865336229233322374638011112635269, paid (364631,54794). This is genuine exact arithmetic, not host truncation.

NATIVE-SUMMARY.json and FINAL-CHECK-LOG.txt give reconciliation including each operation/cohort. The split NATIVE-*.jsonl records capture digests, byte and event counts, debit sums and canonical cumulative pair, outcome, result, exit and separate diagnostic digest for every frozen purchase. One complete ordinary capture is retained as CAPTURE-0001-fromnat-ordinary.txt; other raw bytes are reproducible from their complete frozen start and executable. No unverifiable raw identity claim. Scheduling: the initial lock-per-child process was interrupted only to resume in bounded batches on coordinator direction; its five successful ledger rows were kept and no missing row counted as pass. 23 resumed batches covered the remaining 1,292 purchases without changing inputs, grants or predictions. The final checker v1 model was separately replayed after native: all 1,270 rows and historical v1 comparison records agree, 150,845 modeled events. No native v1 replay claimed.

## 7. Reproduction and remaining authority

From delivery directory, use serial check lock with 1 GiB virtual-memory cap:
```sh
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B panel.py' > MODEL-LOG.txt
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B native_controls.py' > CONTROL-LOG.txt
# For comparison to the authorized historical input data only:
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B compare.py' > PRICE-COMPARISON-LOG.txt
# Native script itself serializes each child via the shared lock and applies 1GiB/40s/64MiB caps:
python -B native.py "$REFERENCE_EVALUATOR" "$CHECK_LOCK" --smoke
python -B batch_native.py "$REFERENCE_EVALUATOR" "$CHECK_LOCK"
```
The prior CSVs live at their original authorized input paths relative to the card staging location; compare.py takes those exact bytes, not another installed image. No pass claimed for any cap, tool error, timeout or host stop. This is author evidence. Independent reviewer should rederive two operations (suggest negative/nonnegative subtraction at x=y+1, and negative divided by negative with R>0), check the equilibrium equation and strict bound, replay a selection and check actual costs. Owner adoption, language-level carrier admission and release qualification remain separate decisions.
