# 0310 — Fractions as an exact E3 library

**PARTIAL — complete candidate fraction carrier, E3 source library, proofs and exact reference-row price model; 669 native purchases pass, two stream caps and five later harmonic sizes NOT RUN.** Every valid mathematical fraction has exactly one representation. The 631 frozen model starts all agree with an independent exact Fraction oracle, including malformed inputs, the Bézout checker, GCD, harmonic sums and linear systems. No new paid event or primitive was introduced. Final-only reduction is often cheaper at small n, repeated reduction wins on both axes at n=19,20,24,28,32,40 in the model; intermediate crossings are not monotone. The supplied Bézout checker is sound and complete on correct witness claims, but not cheaper than the calculator for any of the 98 measured valid claims (strictly greater W and C for all). This is a negative cost finding, not an arithmetic failure or a universal lower bound on all possible checkers. All 581 nonharmonic starts passed on Linux by Dot, plus 43 harmonic and all 45 additional controls. The two 128 MiB stream caps and planned frontier skips leave seven harmonic starts as model-only rather than native passes. Actual details below. No installation or independent external review claim.

## 1. SOURCE and standing

All 160 public byte streams, including both complete nested OUTPUT_BINDINGS manifests, were obtained from the exact public Git objects at LoomLang base 724fd4f12a90571677c37e7b324894c4d02a4260 and the explicitly authorized earlier Dot branches: 0302 at 53f1845667a9658a2554350943732c97b142c5a7, 0303 at 9b032cf36734402b0066fe6e42cef836c56a6253. Independently verified every SHA-256, nested member path, byte length and hash before use; INPUT_BINDINGS.json and HASHES.txt record them. The local integer_base.py is an exact copy of the authorized earlier 0303 library.py, not a modified deployed integer compiler. The new library imports its mathematical expression constructors and saved definitions, uses the integer helpers unchanged, and replaces only the enclosing entry dispatch for these fraction purchases. No unrelated repository file used.

SOURCE (DESIGN.md §16.1, line 2015): the owner adopted four basic kinds, natural, bytes, tuple, case; a tuple has fixed positions and a case can hold another value. §16.2: “A declaration does not limit what a case holds, since the evaluator has no sorts.” Thus a mathematical fraction carrier is a checked subset, not a new evaluator type with enforced denominator constraints. DESIGN §15.11 fixes cumulative logical construction, including formation even on an intern hit; §16.5–16.6 retain total ordinary primitives and paid none edges, not an implicit rational division primitive. §20.9: “If integers do not suffice, bring the rational model with that stage.” This is a candidate library, not a decision enlarging the four built-in kinds. E3/EDITION.md §§a–c governs exactly a3b-pair forms and the case-contribution-one rule, natural arithmetic, structural case analysis and first-match rule selection. Its §f separates actual observation from authority; REFERENCE.md remains a proposed comparison plan. The actual integer source graph and row prices in 0303's REPORT.md, PROGRAM.json, library.py and formulas.py are the named helper contracts.

## 2. PROPOSED carrier and uniqueness

Represent a candidate numerator by 0303's resolved two-case choice zrow: (P(u)=\mathrm{zrow}.0(u)\mapsto u, N(u)=\mathrm{zrow}.1(u)\mapsto-u-1, u\in\mathbb{N}). Its two inverse decoding maps are unique; in particular N(0) means −1, not negative zero. Use the ordered immutable tuple (Q(n,d)=\langle n,d\rangle) with a zrow-integer case n and a natural d satisfying d≥1 and gcd(|n|,d)=1. Interpret it as n/d in ℚ. This is a source-language product holding the two already-checked values, not a new primitive kind. The finite evaluator's exact content keys are sufficient within this subset.

**Proof of existence.** For any rational a/b with b≠0, make denominator positive by moving sign to numerator, call D=|b|. Put g=gcd(|a|,D)>0. Then n=a/g (after sign convention), d=D/g, both integral, d≥1, and gcd(|n|,d)=1; otherwise g could be increased by a common divisor. n/d equals the original value. If n=0, gcd(0,d)=d, so d=1 and P(0) is the unique numerator case. 

**Proof of uniqueness.** If (Q(n,d)) and (Q(m,e)) are both in the carrier and n/d=m/e, then ne=md. For n=0, m=0 and d=e=1. Otherwise since gcd(|n|,d)=1, Bézout gives integers p,q with pn+qd=1. Multiplying by e gives e=pne+qde, both terms divisible by d; hence d|e. Symmetrically e|d. Positive d,e force d=e, then n=m. 0303's zrow bijection forces same tag and natural payload. Ordered tuple content then has the same structural key. Conversely equal keys give equal rationals. This proof does not merge arbitrary raw fraction tuples: e.g. (P(1),2) and (P(2),4) have equal values but *different* observable stored fields. q_read normalizes the second into the first; only then can the content identity serve mathematical equality.

**Why this is an economical form.** On already obtained integer case n and natural d, E3 tuple formation costs (1+β(d)+3,3) = (β(d)+4,3), two distinct supplied fields. No extra tag or sign cell needed: reuse 0303's integer reference. An alternative sign-tagged pair of natural offset and denominator would first form a tuple (β(|n| or offset)+β(d)+3,3), then a case over the tuple (3,2), besides extraction/packing work, destroying the simple reuse of an already obtained integer. An extra fraction case holding our tuple costs (3,2) above the tuple. These comparisons concern formation from existing components, not a proof that all arithmetic layouts/pairing encodings are globally dominated. A raw nonreduced pair can avoid GCD temporarily but cannot be a canonical public representation; compare the summation regimes below.

## 3. PROPOSED public operations, guards and exact errors

The library uses declared result choice qout with four alternatives: qout.0(value) success; qout.1(⟨⟩) zero denominator/reciprocal or division by zero; qout.2(⟨⟩) invalid/noncanonical/wrong carrier; qout.3(⟨⟩) singular linear system (no unique solution established). Error is never presented as a fraction. All public arithmetic results/compare return success tag holding the resulting canonical pair or order value. Certificate check returns explicit natural acceptance bit 1 only if verified, otherwise 0 in its domain. The GCD test function returns natural or qout.2 on wrong kind. Error tags use the operation context to distinguish a zero denominator from a zero reciprocal; if a single reusable error handler must distinguish them, split the tag in a separate design decision.

**Admission at the library boundary, not the E3 choice declaration.** q_rawstatus tests tuple arity exactly two with Length and a guarded natural Eq; only then Get fields. q_isint uses two constructor heads of zrow, matching the payload x and checking it is natural by Compare(x,x); q_isnat uses the same Compare self-test followed by structural matching of order.1(empty), with all-variable fallback 0. Wrong kind Compare/Length is a paid admitted none under E3-b, not interpreted as truth. Wrong natural kind or outer shape returns invalid; a type-correct raw pair with d=0 returns zero-denominator tag. q_status additionally evaluates gcd(size(n),d) and requires one; positive-denominator nonreduced input is invalid at ordinary operations. q_read deliberately uses only the raw-status test, then normalizes a valid positive-denominator pair (including raw zero with d>1). Binary operations check a then b in order: first nonzero status determines result, no operation executed on invalid operands. From-integer validates zrow before forming (n,1). Legacy zsign.1(0), a separate declared control choice, is **invalid**, not interpreted as zero. zrow.1(0) is valid −1, a control executed separately. Arbitrary malformed carrier shapes are covered by these guards within the admitted E3 value kinds; malformed JSON/unresolved/undeclared catalogue input is an earlier reader error and is not claimed to be converted into qout.2. No sort-level checked-result map or installed proof system added.

### Mathematical operations and proof

Let valid a=(n,d), b=(m,e). Define reduction (red(N,D)) for a valid integer numerator and D>0: if N=0 return (P(0),1); if D=1 return original; otherwise g=gcd(|N|,D), divide |N| and D by g exactly, pack sign using 0303, using g=1 fast return. By §2, normalization preserves rational value, produces canonical carrier and terminates.

| Source helper | Mathematical return before qout success wrapper | Proof / exceptional branch |
|---|---|---|
| q_fromint | (n,1) | gcd(|n|,1)=1; embedded integer equals n. |
| q_negcore | (−n,d) | value −n/d, gcd(|−n|,d)=1. |
| q_addcore | red(ne+md,de) | denominator product positive; cross common denominator, red preserves value. |
| q_subcore | red(ne−md,de) | same with difference; signed integer Sub, never truncated signed result. |
| q_mulcore | red(nm,de) | cross product over positive de, red preserves value. |
| q_cmpcore | order of ne vs md | multiply inequality by positive de, integer cmp reversed only inside 0303 negative row logic. |
| q_recipval | (sgn(n)*d, |n|), n≠0 | reciprocal d/n, denominator positive, same gcd(|n|,d)=1, no extra normalization. q_invcore returns qout.1 for n=0 before calling this. |
| q_divcore | q_mulcore(a,q_recipval(b)), b≠0 | product with exact reciprocal. qout.1 for zero numerator of b. |
| q_read | red(n,d) if d>0 raw valid | canonicalizes aliases by the uniqueness theorem; errors otherwise. |

No unsigned Sub is used in signed arithmetic outside the proved 0303 helpers. For q_recipval on negative numerator, constructing N(d⊖1) is safe since d≥1; d=1 gives N(0)=−1, not a negative zero. q_quot is called only with positive g dividing intended magnitude/denominator, so quotient exact and no truncating sign loss. q_magpack uses positive result magnitude or packneg which canonicalizes zero. Harmonic worker subtracts 1 from remaining natural n only when n>0. q_rem subtraction described below is guarded. All uses of Get after input guard are inside the verified pair or internal constructed tuple; top command shape is supplied by the documented dispatch contract.

### Two other error choices and their costs

SOURCE E3-b: literal read R=(1,0); form a case on empty tuple or any compound (3,2), so qout.1(empty) costs an additional (4,2) after its deciding test, literal+formation. This says zero-domain without constructing a wrong numeric answer. Integer division by zero's old pair (0,a) explicitly belongs to that integer divmod convention; treating (0,a) as a *rational answer* would be wrong (and a may not be a positive denominator), so we keep the principle that the exceptional branch is distinguished rather than claim a quotient exists.

Alternative 1: use already admitted option.0(empty), one literal read (1,0) if seeded. It is cheaper, but conflates zero-domain, malformed carrier, noncanonical and wrong-kind none unless another context carries the error. No informative reason. Alternative 2: form an explicit error case carrying the offending already obtained value or input pair. For a compound value one additional local read plus case formation is also (4,2), but projection now exposes the full input, retains an extra reference relation and can expand large payloads. To carry both fraction operands by a newly formed two-field tuple and error case, reads 2R, tuple (5,3), case (3,2) total (10,5). This may be useful evidence but not needed for ordinary error. A third option (not chosen) would be a paid unmatched-call failure: one call event plus argument reads and no returned value; it suppresses later continuation so is not the requested ordinary answer. These are source-level additional prices after domain detection; an interned success/error hit never gives free logical construction.

## 4. GCD, quotient and reduction in E3 events

The old 0303 natural ladder(n,d,w), d>0, is the named helper returning (w floor(n/d), n mod d), proved in its source by descending doubling. q_quot uses its first field with w=1. For GCD we can save construction of quotient by a *remainder-only* variant:

    q_rem(n,d):
      if d>n: return n
      r = q_rem(n,d+d)
      if d>r: return r
      else: return sub(r,d)

Proof: in the base n<d, remainder n. Induct from the recursive result r=n mod(2d), 0≤r<2d. Either r<d already, or d≤r<2d, so subtract d exactly once, yielding n mod d. No saturation can change the mathematical value because the subtraction is guarded and nonnegative. d doubles from positive, so base reached in finitely many levels even for large naturals. For n≥d the depth is floor(log₂(n/d))+2, otherwise one; this is not a bound on paid bit-work, which depends on operand widths each step.

    q_gcd(a,b):
      if b=0: return a
      else: return q_gcd(b,q_rem(a,b))

By the common-divisor equivalence, each common divisor of a,b divides a mod b and vice versa. With b>0 the next second operand is strictly smaller nonnegative r<b; thus terminates, final gcd(a,0)=a. gcd(0,0)=0 by this helper convention, but red and q_status call only d>0, ensuring positive gcd when division by g is taken. Extended Euclidean identity follows inductively: if g=u b+v r and a=k b+r, substitute to obtain g=v a+(u−kv)b; for negative numerators flip the signed coefficient. This supplies existence of canonical Bézout witnesses in §6, not a new E3 extended-gcd primitive. The witness is supplied as input and externally generated in the test oracle.

## 5. SOURCE tariffs and exact compositional price formulas

Use E3-b, not a new tariff. Let beta(x)=max(1,bitlength(x)), a=beta(x), b=beta(y), m=max(a,b), p=beta(2(a+b+2)); h(v)=beta(v) for natural, 1 for tuple/case. Pairs add componentwise.
- R=(1,0): reached entry, local read, literal read, ordinary written call, one callee entry included.
- A(x,y)=(a+b+3(m+1)+4p, beta(x+y)); S(x,y)=(a+b+a+4p+2(m+1), beta(max(x−y,0))); K(x,y)=(a+b+4+4p+2m[a=b],2).
- Wrong-kind Add/Sub/Compare paid (h(x)+h(y)+1,0), selecting admitted none.
- F(h)=(h+2,2) case, T(h1,...,hj)=(sum h_i+j+1,j+1) tuple (even when all fields equal or interned).
- Inside Get G(i)=(2+beta(i),0); outside/wrong kind (h(t)+h(i)+1,0).
- Length tuple j=(1+beta(j),beta(j)); wrong kind (h(t)+1,0).
- Let: initializer then body with value; analysis: subject then selected continuation; rule matching/return transfer: structural, no additional paid event. An ordinary call quotes after all written arguments' earlier distinct producers, no folded duplicate read. Read-only arithmetic sizing follows E3 work funding; normal paid price uses measured result width.

This is an exact source-price function: each expression recursively adds prices of its reached ordered children, then own row if any. A call adds R then the selected target body's price at actual obtained arguments; a let selects body after its initializer, analysis only the matching branch, rules only first complete head. For any case output payload, formation includes its expression price and F of exact h; similarly tuple uses one field per occurrence. The complete 67-definition PROGRAM.json gives the expression recurrence for all branches, including invalid/error guards; library.py Meter executes those exact ordered site trees and adds actual width prices. These are not width-only functions of the initial operand widths since branch path, GCD residues and result widths vary even at equal initial widths (e.g. gcd(6,6) vs gcd(7,6)). Physical time, bytes captured, storage and allocator not predicted by these logical W/C prices.

**Independent exact GCD price recurrence** (body price B; verified numerically on all 55 GCD starts):

    B_rem(n,d) = 2R+K(d,n)
       + R                                      if d>n
       + 6R+A(d,d)+B_rem(n,2d)+K(d,r)
         + (R if d>r else 2R+S(r,d))             otherwise, r=n mod (2d)
    B_gcd(a,b) = 2R+K(b,0)
       + R                                      if b=0
       + 5R+B_rem(a,b)+B_gcd(b,a mod b)          if b>0

The 6R in rem accounts for obtaining n, doubled d (two reads), child call, then two reads for the selected comparison; let has no charge. Public natural validity check B_isnat(x)=7R+K(x,x) (q_nat_eq body 4R+K; q_order_eq matched literal R). Public gcd cost for naturals incl start wrapper = 22R+B_isnat(a)+B_isnat(b)+2K(1,1)+B_gcd(a,b). panel.py independently calculates this direct arithmetic recurrence using Python modulo for the *oracle of prices* only (not executing E3's quotient), and compares with graph traversal event sums. q_quot(n,d) costs 8R+B_ladder(n,d,1) where ladder's body recurrence is exactly bound 0303 formulas.py and REPORT §4.

**Composed operation body prices** (C_* denotes exact body expression cost; B_mul/B_add/B_sub/B_cmp etc of signed integer source are imported from 0303, used unchanged). This gives direct recurrence formulas, with exact width terms above, alongside the runnable graph-model:
- Raw-status shape gate: determine length L(a), eq length to 2 via q_nat_eq, then eq Boolean to 1. Fixed 4R + L(a) + B_nat_eq(length(a),2) + K(shape_ok,1). On failure append literal R. On success obtain numerator and denominator via two 5R Gets; check q_isint(n) (3R+B_isint(n)+K(bit,1)), q_isnat(d) (same pattern), each failure appends R; successful type tests compare d to 0 and select appropriate literal (3R+K(d,0)). B_isint(n) is 2R+B_isnat(payload) for zrow match or R fallback. Wrong-kind variants use the defined K/L wrong-kind rows and the order-rule fallback literal.
- Canonical status: 4R+B_rawstatus(a)+K(s,0). If raw status s≠0 append R; else append 14R+B_size(n)+B_gcd(|n|,d)+K(g,1). Thus complete cost of input guards is paid, including error returns. No typed-input discount assumed.
- q_red: 4R+B_size(n)+K(|n|,0). At zero append 2R+T(1,1). Else append 2R+K(d,1); if d=1 append 2R+T(1,1). Otherwise append 5R+B_gcd(|n|,d)+K(g,1); if g=1 append 2R+T(1,beta(d)), else append 8R+B_quot(|n|,g)+B_quot(d,g)+B_magpack(n,|n|/g)+T(1,beta(d/g)). B_magpack is 2R+F(beta(q)) for P numerator or 3R+B_packneg(q) for N. q_normal(pair)=11R+B_red(n,d).
- q_rawadd/q_rawsub: 32R+B_fromnat(e)+B_mul(n,P(e))+B_fromnat(d)+B_mul(m,P(d))+B_add_or_sub(ne,md)+B_nmul(d,e)+T(1,beta(de)). The terms arise from four Gets, two signed products, signed sum/difference, natural denominator product and tuple formation. q_rawmul=22R+B_mul(n,m)+B_nmul(d,e)+T(1,beta(de)).
- q_addcore, q_subcore, q_mulcore are respectively 4R+B_rawop(a,b)+B_normal(raw). q_cmpcore=25R+B_fromnat(e)+B_mul(n,P(e))+B_fromnat(d)+B_mul(m,P(d))+B_cmp(ne,md). q_negcore=11R+B_neg(n)+T(1,beta(d)).
- q_recipval P(n): 14R+F(beta(d))+B_size(n)+T(1,beta(|n|)); N(n): 15R+S(d,1)+F(beta(d−1))+B_size(n)+T(1,beta(|n|)). q_invcore first 7R+B_size(n)+K(|n|,0), then R+F(1) on zero or 2R+B_recipval(a)+F(1) otherwise. q_divcore same initial check on b, then error R+F(1) or 4R+B_recipval(b)+B_mulcore(a, reciprocal b)+F(1).
- Public unary wrappers pay B_status then Compare status to zero (4R+B_status+K(s,0)); valid path uses 2R+B_target plus F(1) when wrapping result (all compound results here contribute one), else 2R+B_err. Public binary wrappers do same for a then b; valid target call 3R+B_target plus F(1) if needed. Public read uses raw-status rather than canonical status; public fromint uses isint Boolean then tuple and result case. B_err=3R+K(s,1)+F(1). Source step recurrence determines every path even when error. Top dispatcher adds 4R for unary, 13R for binary, 32R for five-field checker (Gets 5+5+6+6+7), 39R for six-field solve (extra Get 7).

The separate price check for GCD direct formulas, exact graph-model rows and native totals are three different evidence types. A supplementary direct mathematical recurrence implementation price_recurrences.py, using the exact bound earlier integer_prices.py formulas and no traversal of PROGRAM.json, independently expanded the successful fraction guards, arithmetic, Bézout verifier and both harmonic schedules. It agreed first run on all 431 pair/valid-check/unary/raw/harmonic starts; with 55 direct GCD price checks this provides 486 independently checked price recurrences. This was a post-native formula audit, not a change to the predictions or a claim the remaining invalid/linear paths had a second direct price derivation. The graph-model executed every actual branch and exact row cost, giving the frozen prices for all 631 starts, not only successes. No new price row for whole fraction operation is claimed.

## 6. Bézout certificate checker: correctness, exact price and negative cost result

Claim consists of two canonical operands a,b, claimed pair c=(N,D) and two signed integers u,v. Public checker first validates a,b canonically just as the calculator does, and validates shape/types/positive denominator for c (raw status, not gcd of claim). Requires sign-canonical u,v. It checks:

1. (uN+vD=1) exactly using integer mul/add/compare.
2. For claimed sum (N d e = D(n e + m d)), or claimed product (N d e = D n m). It uses q_rawadd / q_rawmul and q_eqcore on that raw rational and c, without normalizing raw or computing gcd of claimed c.
3. Accept natural 1 iff all checks succeed, else 0.

Bézout implies gcd(|N|,D) divides 1, hence c is lowest terms with D>0. If claim passes, cross equality with positive denominators proves it has precisely the correct rational value. Uniqueness §2 implies exactly correct canonical pair. Conversely every true canonical result has a Bézout witness by Euclid; supplied correct witness and equality pass. False witness can reject a true result (necessary: checker verifies supplied witness, not existential witness independently). Numerator zero can pass only D=1. For noncanonical claim (2N,2D) no integer u,v can yield 1. All validation uses public checked math, not an assumption of a trusted proof format.

Exact checker price via source body recurrence: the two canonical status guards have the same cost as calculator; append q_rawstatus(c), q_isint(u), q_isint(v) with the ordinary per-call/Boolean comparisons. The Bézout branch evaluates the two signed multiplications, signed addition and compare to P(1), then q_order_eq. The relation branch calls q_rawadd or q_rawmul (above) and q_eqcore (cross integer cmp plus order-head check); no reduction/GCD of candidate. Each passed Boolean condition pays its ordinary 3R+K(bit,1) or zero-status comparison and chosen continuation; the exact source expressions in q_checkadd/q_checkmul and q_bezout, plus full width formulas above, give both success and short-circuit rejection prices. The checker accepts no shortcut based on equal denominators or a copied value without checking both requirements. The model and actual matched price pairs are in PRICE-COMPARISON.json and predictions/native ledgers.

INFERENCE (measured): on every one of 49 valid sum claims and all 49 valid product claims, checker W > calculator W **and** checker C > calculator C, even excluding incorrect witness tests. This is a clear failure of "the witness is necessarily cheaper". Common baseline validating both operands makes this comparison fair; certificate includes extra wide multiplications and Bézout identity even when reduction is trivial. Concrete 0/1+0/1, witness u=0,v=1, calculator (W,C,E)=(1278,103,305) vs checker (2164,175,518); product calculator (1194,92,275) vs checker (2080,164,488). This exact counterexample alone refutes universally cheaper **this checker**, but does not prove no alternative cheaper source checker can exist. All 32 planted wrong witness, wrong result relation, deliberately nonreduced claim and legacy sign-kind witness tests reject as predicted in the modeled bank (native status below).

PROPOSED improvement, NOT RUN: supply also the positive common scale (g) witnessing raw numerator N_raw=gN and raw denominator D_raw=gD (not only Bézout). Check the two scale products and Bézout identity rather than cross multiply both denominators against a raw result. This could save quotient and GCD on hard cases, especially if large raw terms share a huge gcd, without weakening canonicality. A new fixture should compare both check formats on long common-factor families with same validation boundary; no price win assumed. Alternatively for trusted internal loops keep a canonicality certificate from prior construction, but public calls still need their explicit input contract; cannot credit a discarded guard as representation speedup.

## 7. Adding many fractions — exact harmonic study

Both arms add 1/k in increasing k from 1..n starting at (P(0),1); 1/k already canonical. Both use the *identical* raw add kernel and same exact argument ordering. Repeated arm normalizes after every raw addition (q_addcore), final-only arm keeps raw integer numerator and positive denominator (q_rawadd), then normalizes exactly once at finish. Both preserve equality by induction: (A,D)+(1,k) produces (Ak+D,Dk), representing the next partial sum. Each method's final result is canonical by the same red; uniqueness proves equality of final shapes. Raw denominator of final-only arm is n! prior to reduction; repeated reduction can prevent avoidable growth repeatedly. For raw acc the internal worker does not misuse a noncanonical pair as public fraction: the raw helper explicitly operates on valid integer/natural pair and positive denominator, never claims lowest terms until normalization.

Cost recurrence: body of walk starts 2R+K(remaining,0); at zero append R (return accumulator). Otherwise append 9R+A(k,1)+S(remaining,1)+F(1)+T(1,beta(k))+B_selected_add(acc,1/k)+B_walk(next), where selected add is raw or core and next values include actual carried raw or canonical pair; all widths derive from exact numerator/denominator sequence. Entry adds isNat Boolean cost, initial (P(0),1) formation, worker call and qout case; final-only adds C(q_normal,worker result), i.e. one call and exact B_normal after the walk. The bound library source is the definition of these recurrences; model counts every event. This is not a factorial versus gcd performance assertion in isolation: repeated GCD may dominate at small n; raw denominator bloat dominates later, and there is no guarantee of a universal fixed crossover.

Model exact prices for each frozen n, 0..20 then 24,28,32,40. Both methods returned the identical canonical H_n (full exact value in PRICE-COMPARISON.json) for all 25 sizes. Here W/C are cumulative logical debit of complete candidate source run. Actual native frontier separately below.
| n | each-step W,C | final-only W,C | cheaper W | cheaper C |
|---:|---:|---:|---|---|
| 0 | 105, 13 | 154, 18 | each | each |
| 1 | 918, 90 | 915, 90 | final | tie |
| 2 | 2,767, 244 | 2,686, 237 | final | final |
| 3 | 5,371, 459 | 4,714, 411 | final | final |
| 4 | 10,866, 913 | 9,212, 799 | final | final |
| 5 | 15,622, 1,302 | 14,808, 1,293 | final | final |
| 6 | 24,647, 2,063 | 18,595, 1,643 | final | final |
| 7 | 30,518, 2,548 | 27,864, 2,538 | final | final |
| 8 | 44,497, 3,762 | 37,442, 3,481 | final | final |
| 9 | 54,230, 4,581 | 52,568, 4,995 | final | each |
| 10 | 75,692, 6,572 | 63,916, 6,221 | final | final |
| 11 | 88,019, 7,687 | 84,293, 8,472 | final | each |
| 12 | 116,046, 10,305 | 102,313, 10,297 | final | final |
| 13 | 133,828, 11,901 | 135,759, 13,988 | each | each |
| 14 | 174,477, 16,000 | 159,502, 16,847 | final | each |
| 15 | 216,287, 20,276 | 191,885, 20,621 | final | each |
| 16 | 261,430, 24,733 | 234,938, 25,370 | final | each |
| 17 | 287,617, 27,204 | 283,525, 30,950 | final | each |
| 18 | 342,394, 32,910 | 328,961, 36,761 | final | each |
| 19 | 372,483, 35,770 | 398,651, 44,549 | each | each |
| 20 | 436,519, 42,404 | 454,507, 51,519 | each | each |
| 24 | 656,955, 64,817 | 797,975, 93,376 | each | each |
| 28 | 1,007,890, 101,919 | 1,329,208, 159,306 | each | each |
| 32 | 1,425,307, 147,067 | 2,076,785, 254,503 | each | each |
| 40 | 2,658,793, 283,686 | 4,283,226, 539,888 | each | each |

At n=13 repeated first wins both axes among nonzero n, then W reverses n=14..18 (C remains cheaper repeatedly). At n=19,20,24,28,32,40 repeated wins both axes. No untested n values inferred. At n=40 repeated W 2,658,793 vs final 4,283,226 (38% less), C 283,686 vs 539,888 (47% less), despite more paid events (99,107 vs 71,366). Thus event count alone is a misleading measure of logical work when widths differ. Recommend reduction at each ordinary user-visible arithmetic call to preserve the canonical contract; internally a fold whose user permits raw temporaries can use batch reduction for small expected terms, then test adaptive denominator-width threshold (future experiment, not tuned here). Do not claim a uniform threshold from n=13/19 or physical time from W.

## 8. Exact small linear system with in-program check

PROPOSED q_solve expects six canonical fractions in order a,b,c,d,e,f for a*x+b*y=e and c*x+d*y=f. Validate all six. Determinant δ=ad−bc by exact rational operations; if zero, return qout.3(empty), making no claim of consistency or infinitely many solutions. Otherwise x=(ed−bf)/δ, y=(af−ce)/δ by exact reciprocal and multiplication. Algebra (expansion) proves both equations; nonzero determinant also implies unique solution by eliminating either variable or Cramer's rule. Both x,y are canonical after q_mulcore normalization. The program recomputes the two original left-hand sides with q_mulcore and q_addcore and compares them to e,f with q_eqcore; only when both checks pass it returns qout.0(tuple(x,y,1)); else qout.2. The in-program check shares the library arithmetic, so it is not an independent arithmetic oracle. The separate Python Fraction oracle calculates the solution and substitutes it independently, and the matched native output supplies implementation evidence.

Two actual mathematical examples (frozen):
- 2x+3y=1, 5x−y=2: δ=−17, x=7/17, y=1/17. Both equations verify.
- Hilbert-style rational system x+y/2=1/3, x/2+y/3=1/4: δ=1/12, x=−1/6, y=1. Exact check: −1/6+1/2=1/3, −1/12+1/3=1/4. This illustrates a useful computation not reducible to integers without clearing denominators. One singular and one noncanonical-coefficient control return the specified error tag, not a plausible solution.

## 9. Frozen predictions, model evidence, and actual runs

PROPOSED panel freeze in FREEZE.md preceded model evaluation. All numerical expected fraction outputs use Python standard-library Fraction and independent arithmetic; valid Bézout witnesses generated via a separate extended Euclid recurrence and independently checked before graph model. No external arithmetic helper used by E3 graph execution. Graph static audit checks all site trees, local binders, call arities, full analysis coverage, and B14 primitive/Get/Length operands after peeling lets; 67 definitions, 144 analyses, 212 primitive sites, 1 length, 82 gets, 508 written call positions. Separate value model executes paid operand order and rule selection and exact width functions, 631 completions, no model cap, cumulative 996,071 paid events, max 99,107. GCD direct formula checked independently on all 55 cases.

Panel counts: 245 pair arithmetic/comparison/division, 98 valid certificate claims, 27 unary/embedding, 11 raw canonicalization, 109 malformed/noncanonical/legacy sign input controls, 32 invalid claims, 55 GCD, 50 harmonic schedule values, 4 linear systems. Total 631 ≥300, exact expected typed outcomes. For malformed inputs a supplied zrow negative-zero impossible; legacy sign tag N(0) is visibly wrong carrier and is rejected, whereas 0303 zrow.1(0) correctly interpreted −1. No output fabricated for invalid inputs; explicit qout alternative. Frozen per-start line bytes and SHA-256, exact grants (W,C), expected typed value/display and paid count in PREDICTIONS-*.jsonl. PROGRAM.json plus library.py and exact input row determine every complete JSON start, no hidden fields. Fifteen representative complete EXAMPLE-*.json files included; generator reconstructs each other byte-exact start and verifies hash prior to execution. This avoids duplicating the identical 67-definition graph hundreds of times.

Optional native controls: 30 one-short grants and 15 linked-exact samples; certain operation representatives select entry Commit, expected debit (1,0) and immediately-after-Commit pair (W−1,C). These are frozen in CONTROL-PREDICTIONS.jsonl. Native compares all ordinary result/projection, paid totals and commit count, and controls' first unfunded stop/prefix or linked sample. Output byte hashes authorize later replay, not a byte-exact independent compiler comparison.

**RUN ON LINUX BY DOT — 669/676 frozen planned purchases PASS.** The full panel comprised 631 exact-grant model starts and 45 controls. Exactly 671 native launches, 669 actual complete matches, 2 incomplete stream caps and 5 NOT RUN frontier skips. All 581 nonharmonic starts, 43 harmonic starts and all 45 controls passed; two extra smoke launches also passed. Exact ordinary result, including explicit qout success/error, natural checker acceptance bit, work and construction debit sum, committed prefix increment count, final cumulative pair, linked sample and one-short stops were compared as applicable. No semantic mismatch on any completed capture. Model exact prices continue at all sizes; the two incomplete captures are NOT PASS, even though their mathematical predictions are available. Independent ledger reconciliation and all input/start byte hashes matched (NATIVE-SUMMARY.json, SUMMARY-LOG.txt). 

| Cohort | Planned exact grants | Actual complete PASS | Cap | NOT RUN |
|---|---:|---:|---:|---:|
| Pair |245|245|0|0|
| Valid checker |98|98|0|0|
| Unary/from integer |27|27|0|0|
| Raw pair normalization |11|11|0|0|
| Wrong input/control carrier |109|109|0|0|
| Bad claims |32|32|0|0|
| GCD |55|55|0|0|
| Harmonic schedules |50|43|2|5|
| Linear systems |4|4|0|0|
| One-short axis |30|30|0|0|
| Linked-exact |15|15|0|0|
| **Total** |676|669|2|5|

Native harmonic frontier: both schedules pass at n=0..20; at n24 repeated reduction hits the stream cap (0620-harmeach, SIGXFSZ exit −25 with 134,217,729 captured bytes), final-only n24 passes. Final-only n28 hits the same cap (0623-harmfinal), after which the predeclared resource frontier stops larger starts in that arm. Repeated n28,32,40 and final n32,40 are NOT RUN, model-only; two capped partial prefixes not compared as results. Each cap is recorded with actual prefix byte/hash and paid prefix, not arithmetic refusal or a result. The user can examine model prices beyond the native frontier without confusing them with actual native totals. No timeout/fatal abort on other cases; no lowering of limits or tuning of inputs after seeing data.

**Actual linear projections and prices:** 
- 0628-solve: qout.0(⟨⟨zrow.0(7),17⟩,⟨zrow.0(1),17⟩,1⟩), W40,136 C3,249, 5,901 paid events. 
- 0629-solve: qout.0(⟨⟨zrow.1(0),6⟩,⟨zrow.0(1),1⟩,1⟩), W42,905 C3,382, 6,653 paid events. Negative offset payload zero represents −1, so first solution −1/6. Both actual in-program substitution checks returned 1 as required.
- 0630-solve: singular qout.3(⟨⟩), W6,459 C495, 1,231 paid events.
- 0631-solve: noncanonical coefficient qout.2(⟨⟩), W791 C52, 152 paid events.
All four are measured reference outputs, not predicted-only examples.

**Exact build identity.** Verified earlier workshop rebuild in this session: Linux x86_64 glibc 2.41, GCC 14.2.0, Python 3.12.16, OCaml 4.14.1 locally built, GNU m4 1.4.19, GMP 6.3.0 --disable-assembly, Zarith 1.13. Public reference/ocaml tree exactly matches 0302 tree 22ea2be9752edd2053461e4f10e01fb579fc0141, 18 staged regular source locks matched; Linux compatibility module supplies List.find_index/filter_mapi in prior link order, no actual repository source edits. Recomputed ELF SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad before both smoke and full panel. No owner-PC run, installed compiler acceptance or native C correspondence. One child per purchase, 1GiB virtual-memory, 40s elapsed and 128MiB/channel caps, shared slot batches ≤200 or about 5s active (finish begun child before releasing). 24 batches. Raw stdout obtained across attempted runs 2,902,685,909 bytes (captured to bounded temporary files and hashed, not retained wholesale); 628,682 successful paid Commit transitions and 132.037s total child capture/parse time excluding slot wait. Timing not treated as a proof of tariff efficiency. NATIVE-RUNS-01..05.jsonl give each actual result, exact input hash, terminal reason, W/C and paid count, raw stdout/stderr digests and byte sizes, linked sample or cap/skip. Representative capture prefix for first ordinary and linked operation preserved; full output hashes are not comparison against a nonexistent byte oracle. emit_start.py emits any frozen complete document and checks its own bytes against prediction. Model prices for all 631 and measured results of 669 purchases are separately labeled.

## 10. Reproduction, review and next decision

From delivery directory with verified workshop executable and shared lock variables, serialize checks and cap virtual memory at 1GiB:
```sh
flock "$WORKSHOP_LOCK" bash -c 'ulimit -v 1048576; python -B panel.py' > MODEL-LOG.txt
flock "$WORKSHOP_LOCK" bash -c 'ulimit -v 1048576; python -B analysis.py' > ANALYSIS-LOG.txt
flock "$WORKSHOP_LOCK" bash -c 'ulimit -v 1048576; python -B controls.py' > CONTROL-LOG.txt
# Native runner checks native freeze, exact executable and start hashes, takes lock for bounded batches.
ulimit -v 1048576
python -B native.py "$REFERENCE_EVALUATOR" "$WORKSHOP_LOCK" --smoke
python -B native.py "$REFERENCE_EVALUATOR" "$WORKSHOP_LOCK"
# Supplemental independent direct mathematical price audit:
flock "$WORKSHOP_LOCK" bash -c 'ulimit -v 1048576; python -B price_recurrences.py' > RECURRENCE-LOG.txt
```
The native pending set is stable by (key,observer); keep ledger rows if resuming. Model cap, native timeout/stream cap/storage signals and frontier skips are explicit nonpasses. For external review: use independent derivation of ten prices (suggest fromint0; invalid legacy zsign read; q_read(-12,18); gcd(6,4); gcd(144,89); add(0,0); div(−1/2,1/3); checkadd(0,0,0,u=0,v=1); harmonic n=2 both schedules; treat these as ten representative calls choosing the two harmonic arms separately). Verify uniqueness using Bézout divisibility proof, especially zero and negative numerator, and repeat selected native offers. The owner must still decide whether cost/canonicality strategy for a later arithmetic stage warrants a different typed boundary or representation. No new price, actual installed proof obligation or theorem outside these premises adopted here.
