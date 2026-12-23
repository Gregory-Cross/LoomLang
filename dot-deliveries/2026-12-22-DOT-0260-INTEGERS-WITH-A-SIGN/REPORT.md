# 0260 — Integers with a sign: a representation decision for Loom

**PARTIAL — a complete author mathematical proposal and finite program model; no installed result or new kind adopted.** I recommend a canonical sign-tag **theory-defined sort first**, carried by existing cases holding naturals. The decisive separation is the existing evaluator's exact structural content identity: a unique zero and a unique representation of each signed integer make it usable without changing global interning. A difference-pair quotient is an excellent mathematical presentation of the integer carrier, but raw pairs have aliases that the present store must not merge. A new built-in integer remains a separate, deliberate design choice. All seven operations have definitions, proofs and explicit price recipes. The candidate E3 program object has 19 definitions and 286 sites; its model passed all 18,727 runs on the requested finite domain, including recursive source-level multiplication/division (not new E3 primitive rows). 1,641,500 paid events were modeled. The actual installed descriptor, complete start-envelope admission, canonical byte stream, storage, actual runtime and independent reviewer replay are **NOT RUN**; new proposed tariffs have not been approved.

SOURCE: ten public blobs were acquired individually by the root Dot with Git at immutable LoomLang commit `7bae139e15a710fc57c1136afbb8a795c8b267cc`; build.py rehashes their exact bytes under the serial 1 GiB check. The public list and every SHA-256 are in INPUT_BINDINGS.json. Only those files are technical premises. References to other pages within them are opaque labels, not opened sources. Nothing is installed, built, or changed in Loom.

## 1. The decisions that stand

The distinctions between mathematical sorts, the evaluator's representation kinds, and a concrete compiled representation are essential. The following short source quotations use physical line numbers at the pinned commit. All proposed rows remain proposed.

| SOURCE | Exact quotation and location | INFERENCE for this card |
|---|---|---|
| DESIGN.md:2015, §16.1 | “The project owner adopted four basic kinds now: an exact natural number, bytes, a tuple and a case.” | This is the existing basic-kind decision. Integers can be a theory's mathematical carrier with a case/tuple holding; a fifth built-in kind requires reopening that decision. |
| DESIGN.md:2015 | “A case holding a tuple represents a tagged product. There is no separate tagged-value kind.” | A sign case is not a newly invented representation kind. |
| DESIGN.md:2025, §16.2 | “A declaration does not limit what a case holds, since the evaluator has no sorts.” | The sign sort's canonicality (natural payload, no negative zero) is a mathematical premise; merely declaring a two-case choice is **not** its check. |
| DESIGN.md:1867, §15.2 | “For $v, w$ not sequences, $\mathrm{node}(v) = \mathrm{node}(w) \iff v = w$ in content (interning)” | Exact equal content gets one identity; semantic equality of differences does not turn different ordered tuple contents into identical nodes. |
| DESIGN.md:1967, §15.11 | “A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once.” | Charge every signed wrapper/tuple formation actually reached. An intern hit is not a free formation. |
| DESIGN.md:1967 | “On the specified zero-divisor branch which forms a tuple from the admitted zero and the obtained dividend, only the tuple is new.” | Do not change the existing natural edge or its construction semantics. A *source* signed wrapper can form a sign case and pay for it; a *new primitive* should preserve the natural edge's discipline. |
| DESIGN.md:1973 | “Check work first, then measure the exact size of the result, then commit everything together. If both limits fall short, report work as the primary reason and retain the construction shortfall in the record.” | A new numeric primitive needs a header quote, a safe result/scratch reservation and work/size/commit evidence, not a signed arithmetic result at zero work. |
| DESIGN.md:2056–61 | “No primitive fails.” “In general $\mathtt{sub}(a, b) = \max(a - b, 0)$ and $\mathtt{divmod}(a, 0) = \langle 0, a \rangle$.” | Keep natural subtraction truncated and divmod total at zero. New signed operations must not reinterpret names or old runs. |
| DESIGN.md:2073 | “A primitive given a value of the wrong kind” → “`none`” | Existing natural add/sub/compare on an obtained case need not perform signed arithmetic, even if the case has a mathematical integer meaning. Use explicit helpers or a distinctly named reviewed row. |
| DESIGN.md:2044,2048, §16.4 | “cases | first by choice (name: shorter first, then byte by byte; then count), then by case number, then by what they hold” and “`compare` takes naturals only.” | Structural store order is not signed numeric order, and a signed sort's mathematical order needs its own comparator. |
| DESIGN.md:2249, §19 | “Done when a fold over the integers is split, the same fold over floating point is left alone” | There is an integer mathematical use case; it is not a decision to extend the evaluator kinds now. |
| DESIGN.md:2336, §20.9 | “Review exact arithmetic when the first SRE stage’s requirements are written.” “If integers do not suffice, bring the rational model with that stage.” | Consider a rational model with requirements, not an implementation commitment today. |
| E3/EDITION.md:9,11,15 | “Both names cover entry, literal, local, let, call, tuple, case, add, sub, compare, length and get.” “`a3b-pair` adds analysis and rule-selection” and “Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters.” | Candidate uses a3b-pair root definitions and case analysis, does not write primitive mul/divmod or any loop form. No new edition or price row is presumed installed. |
| E3/EDITION.md:59, §E3-c | “Keep exact natural digits, ordered child names and resolved case tag plus payload name as disjoint durable keys. A hit keeps the name and records interned true.” | Case identity and tuple component order are genuinely parts of value keys. |
| STORE-IDENTITY.md:17,35 | “Where two hashes agree and both contents are in hand, the contents are compared: a collision is a refusal, never a merge.” “Two nodes with equal structure are one node” | Do not identify a pair alias by hash, or turn mathematical equivalence into global store identity without a normalization proof. |
| ADD.md:7; SUB.md:13–16 | The existing rows give c=bits(x+y), and the subtraction value “z = max(x−y,0)” with c=β(z). | All underlying natural operations stay exact. |
| MUL.md:7–11 | “R=a+b and T=8p”; “w = a+b+R+T+2(ab+R).” | A proposed natural multiplication tariff exists, distinct from executing a recursive source helper in E3. |
| DIVMOD.md:7 | “On ordered obtained naturals n,d with d>0, ordinary divmod gives the pair (q,r) uniquely determined by n=dq+r and 0≤r<d.” | Use the same positive-denominator Euclidean mathematical condition. |
| COMPARE.md:7,9 | “Use ordinals 0, 1 and 2 for x<y, x=y and x>y, respectively.” “Its header and payload slot cost c=2, including on a content hit.” | Signed comparisons return the same order choice but compute order differently. |
| SHIFT.md:13–14 | “left shift:   L(x,n) = x·2^n”; “right shift:  R(x,n) = ⌊x / 2^n⌋” | These are proposed *natural* meanings. Do not casually apply the right shift to signed negatives. If later requested, floor division or toward-zero right shift would be a separate signed decision. |
| RESULT.md:3,5 | “An evaluated symbol receives checked arguments and its result is checked before use.” “An accepting record alone supplies no checked-action totality, literal-check execution or field-admission proof.” | A real theory sort must check input/result invariants under its own named allowance. E3's trial excludes result_maps (E3 line 11), so a candidate evaluator helper is not that completed checked action. |

PROPOSED: retain every one of these decisions. Introduce a named integer theory with checked representation obligations; do not add the integer *kind* until the owner explicitly approves that change. Note that COMPARE on tags itself is still wrong-kind, not a free shortcut to zcmp, and that two equivalent mathematical representations may have different prices under different programs.

## 2. Three ways to hold the mathematical integers

All constructions below have a mathematical carrier ℤ and operations on it. Distinguish equality in that carrier from evaluator node equality and from display names.

### 2.1 A sign as a declared case tag (recommended now)

PROPOSED. Declare `zsign` with two alternatives. `Z_+(m)=zsign.0(m)` for m∈ℕ and `Z_-(m)=zsign.1(m)` for m∈ℕ and m>0. The sort is the subset of those immutable case values satisfying those conditions; the interpretation is θ(0,m)=m, θ(1,m)=−m. The constructor `pack(s,m)`, with s∈{0,1}, chooses tag 0 if m=0 and otherwise s. A natural needs an explicit embedding `Z_+(m)`; never silently identify a bare natural 3 and zsign.0(3) as one value.

INFERENCE. θ is onto: choose (0,z) for z≥0 and (1,−z) for z<0. It is injective: equal signed integers are either both strictly positive, both strictly negative, or both zero; in each case their tag and magnitude are forced. Thus semantic equality on this restricted sort coincides with exact case content equality, assuming the same resolved declaration. The one zero is zsign.0(0). Smallest separator if the restriction is omitted: zsign.0(0) and zsign.1(0) have distinct tags/durable keys while both decode to 0. A wrong payload such as zsign.0(⟨⟩) may pass the evaluator case syntax but is not in the proposed sort. Neither is silently admitted as an integer.

PROPOSED mathematical ingress: check the exact resolved choice/count, ordinal, natural payload and canonical-zero condition. On a noncanonical sign at a trusted normalization boundary use `pack`; if a checked literal promises canonicality, refuse the malformed literal rather than change its purported content. Charge the gate's check separately under RESULT. Return every result in the canonical subset. No wrapper can turn a malformed value into an ordinary trusted input by declaration alone. The candidate model below explicitly restricts starts to the proven subset.

### 2.2 Difference pairs modulo equality (excellent mathematical construction, awkward raw store representation)

PROPOSED. Start with ℕ×ℕ. The meaning of P=(p,n) is p−n. Write P∼Q for p+v=n+u where Q=(u,v). This is exactly equality of differences, hence an equivalence relation. Alternatively transitivity follows from canceling the common middle sums in the two equations. Every integer is represented by many pairs: (0,0)∼(1,1)∼(2,2). Quotient classes, not tuples themselves, are unique mathematical integers.

Canonical normal form N(p,n)=(max(p−n,0),max(n−p,0)). It preserves the difference and min of its fields is zero. It is idempotent, and two canonical pairs of equal difference must agree: nonnegative difference forces negative field zero (both zero at zero), negative difference forces positive field zero. So two choices exist:

- Raw pairs with semantic equality ∼, distinct underlying keys. Every equality-sensitive use (index, greatest lower bound, mathematical claim, memo on quotient identity) must map through a proved normalization/equivalence mechanism. Cannot use ordinary interning as quotient equality.
- Normalize on input and output. Keep only min(p,n)=0; use existing E3 tuple identities and mathematical equality then coincides with content equality. Unique zero (0,0), two ordered slots regardless of alias. Example (4,7) normalizes to (0,3), never to (4,7) in the canonical sort.

The representation uses an ordered tuple of two naturals. Even though one is zero it is not a free removed field: tuple formation charges three logical cells (§15.11). Comparing raw pairs (1,0) and (2,1) illustrates an equal difference with different structural content. Do not teach the general interner that these two tuples are equal; for ordinary products the distinct components are observable using get.

### 2.3 A proposed new built-in integer kind (later)

PROPOSED, not adopted. Use the same canonical sign-and-magnitude data mathematically as §2.1, but make an evaluator-level integer representation with a distinct resolved kind tag, a sign cell and canonical natural magnitude digits stored inline. Its value key is disjoint from naturals/bytes/tuples/cases, e.g. (new-kind,sign,canonical-magnitude-digits); not (display text) and not a machine word's raw bits. Zero has sign 0, width 1 and digit 0. The canonicality proof above applies verbatim. Signed values have one representation per integer *within that kind and descriptor*; bare natural n and signed n remain different values. Conversion is explicit.

Physical representation is not dictated: signed binary limbs, compact small values or a representation theorem permitting a machine integer could realize the same carrier. Any host layout must prove the value relation and sizing/overflow/ownership conditions; it is not covered here. For this *proposed* new logical pricing convention an integer result costs 1+bits(|z|) cells (logical sign cell, magnitude digits, no hidden payload); one tag/slot from an already obtained case belongs to §2.1 instead. A sign, magnitude width and zero flag are checked and held as metadata of the kind; the extra zero flag/physical layout is a separately qualified storage matter (§15.13), not a free logical magnitude. No unchecked sign or zero metadata.

This needs an owner decision: extend §16.1 and reconsider §16.4 total kind order, literal syntax/admission, exact kind comparisons, construction prices, descriptor/digest bytes, parser/image, evidence, runtime/result ownership and immutable value key. Preserve the old four-kind rules and old encoding in old editions; use a new distinctly named descriptor for a signed kind. Do not implicitly coerce natural arguments. An integer sort and operations in a theory do not require making a new built-in kind.

## 3. Exact mathematical operations and proofs

Let signed operands be represented by (s,a),(t,b), with s,t∈{0,1}, a,b≥0 and the single zero condition, and let I(s,a)=(−1)^s a. Let P(s,a) denote canonical pack, and let `N` be the pair normalizer. Logical equality of the sign-tag/built-in carriers uses the unique representative; the quotient representation uses ∼. All ordinary results of the first construction below are case-tag values, including absolute value; a separate `mag` returns the natural magnitude. Compare returns the existing order choice, not a signed integer. Divmod returns a tuple of two signed integers, even though the remainder is nonnegative for nonzero divisor.

| Operation | Sign-tag / proposed built-in mathematical definition | Difference pair raw operation (p,n),(u,v), then N where a pair is returned |
|---|---|---|
| add | if s=t, P(s,a+b); if signs differ, compare a and b, P(s,a−b) for a≥b, P(t,b−a) otherwise | N(p+u,n+v) |
| sub | add first operand to negation of second | N(p+v,n+u) |
| mul | P(s xor t,ab) | N(pu+nv,pv+nu) |
| compare | if s≠t, negative precedes nonnegative; if s=t=0 compare a,b; if s=t=1 compare b,a | compare p+v vs n+u |
| negate | P(1−s,a) | N(n,p), or swap already canonical fields |
| abs | P(0,a) | (|p−n|,0), derived by natural subtraction of min from max; for canonical pair use p+n |
| divmod | for b>0 take a=bk+e, 0≤e<b. If s=0 or e=0, q=P(s xor t,k), r=P(0,e); if s=1 and e>0, q=P(s xor t,k+1), r=P(0,b−e). At b=0 return (P(0,0), original x). | N each operand first, get its tag from the nonzero negative component, magnitude p+n; apply signed formula and map q,r to canonical pairs. At zero divisor return canonical zero and numerator, even if numerator was raw. |

These are derived mathematical operations, not reassigned evaluator primitives. Direct sign XOR is not a new E3 operation; program uses comparison of natural signs.

**INFERENCE proofs.** For addition with common sign, distributivity gives θ(result)=(−1)^s(a+b). With opposing signs the magnitude difference's sign is the one with larger magnitude; equality gives the canonical zero. Truncation occurs only after selecting the ordered operands whose difference is nonnegative. Negating flips the sign of every nonzero magnitude and maps zero to itself, so sub=x+neg(y) has the integer difference. Product follows from (−1)^(s+t)=(−1)^(s xor t), and pack removes negative zero. Ordering across signs separates negative values from all nonnegative ones; for two negative values multiplication by −1 reverses order. Absolute value replaces sign by 0, always canonical. All sign-tag/built-in formulas are well-defined on the canonical carrier, since no nonzero output has sign 1 and magnitude 0.

For the pair carrier, p+v=n+u is exactly equality of differences; compare p+v with n+u is exactly compare p−n with u−v by adding n+v to both sides. The three binary raw pair formulas expand to (p−n)+(u−v), (p−n)−(u−v), and (p−n)(u−v)=pu+nv−pv−nu. Negating (n,p) changes the sign; taking |p−n| gives the nonnegative magnitude. Normalization preserves the difference, so each operation is independent of representatives, and canonical results are unique. For division use the same signed magnitudes and unique signed q,r; normalization before division preserves all mathematical inputs.

**Euclidean division chosen, b>0.** Require x=yq+r, 0≤r<|y|, including when y<0. For nonnegative x or exact division of a negative x, the sign XOR on k gives yq=(−1)^s bk and r=e when s=0, otherwise 0. For negative x with e>0, yq=−b(k+1), so yq+(b−e)=−bk−e=x and 0<b−e<b. Given two pairs (q,r),(q',r') with this condition, y(q−q')=r'−r; the right side's absolute value is <|y|, so the multiple is zero, then both values agree. There is consequently no choice of quotient algorithm or rounding left unclear for nonzero divisors.

Three common conventions on integer division differ: truncation toward zero has remainder taking dividend's sign; floor of x/y has remainder sign of divisor; Euclidean remainder is always in [0,|y|). Examples on (−5,2) are truncation (−2,−1) and Euclidean/floor (−3,1); on (5,−2) Euclidean (−2,1) agrees with truncation but floor gives (−3,−1); on (−5,−2) Euclidean (3,1) differs from floor/truncation (2,−1). Choose Euclidean here because the canonical remainder can always be interpreted as a natural representative and the positive-divisor natural result remains unchanged. The choice needs approval for a new library or kind.

**Zero edge is deliberately total, not Euclidean division.** When y=0, propose (0,x), following the natural DESIGN decision and no-primitive-fails discipline; the equation x=0·0+x holds but no remainder can satisfy 0≤r<0. Do not assert Euclidean uniqueness there. In the signed mathematical sort this is an explicit branch; any algorithm requiring positive divisor must have that premise and cannot use this default as a quotient theorem.

**Small separating cases.** 0 negated is not a second zero. 1+(−1)=0 is sign cancellation; (−1)×0 =0; (−2) < (−1) although magnitude 2>1; 1−2 =−1 differs from natural subtraction 0; (−5)/(−2) separates all signed-division conventions above. Raw zsign tags do not order the integers structurally and existing `compare` on two tags returns the wrong-kind none.

## 4. Prices, composition and cost comparison

SOURCE: E3/EDITION.md:19–53,59–71; ADD:7–11, SUB:11–26, COMPARE:7–23; MUL:7–15 and DIVMOD:7–15 separately proposed. The arithmetic prices refer to paid events **after their operands have been obtained**; there is no claim of common host time.

Write β(n)=max(1, bit_length(n)), h(n)=β(n) for a natural, h(v)=1 for any case or tuple. For natural operands (values x,y) denote A, S, K, M, D the following pairs:
- A(x,y)=(a+b+3(m+1)+4p, β(x+y)).
- S(x,y)=(a+b+a+4p+2(m+1), β(max(x−y,0))).
- K(x,y)=(a+b+3+4p+1 + [a=b]·2m, 2), order case over admitted empty.
- M(x,y)=(a+b+(a+b)+8p+2(ab+a+b), β(xy)), proposed MUL trial, **not** a3b row.
- D(x,y) with y>0: let k=max(1,a−b+1), ℓ=min(a,b), R=3+k+ℓ. Work a+b+R+T+γ where (T,γ)=(8p,2R) if a<b; otherwise (b+1+8p,8a(b+1)+2R). Construction 3+β(q)+β(r). This is the proposed DIVMOD trial, not E3.
Here a=β(x), b=β(y), m=max(a,b), p=β(2(a+b+2)). Define tuple T(vs)=(Σh(v)+j+1,j+1); case F(v)=(h(v)+2,2). Local and literal reads, written calls after obtaining args, and top entry each cost (1,0). In-range get on tuple position i costs (2+β(i),0); add the required operand reads. Let, case selection and return transfer are structural and charge no extra event; each selected body's reached reads still pay. Assumptions: full required paid rows present, one uninterrupted run, all starts in the specified sort and have sufficient both grants. Never silently give a missing E3 operation a zero price.

### 4.1 Price of the sign-tag source program

The candidate program uses only the E3 forms stated above. A precise **executable mathematical cost expression**, without a permanent guessed signed primitive charge, is the recursion `price` / `eval` in model.py: sum the exact pair for each reached paid occurrence in evaluation order, count each call once after its actual ordered argument positions, choose only the reached analysis branch; let and result forwarding do not add a fee. For each helper, its price is the sum of its expression tree's paid events, including argument expressions, as specified by PROGRAM.json and the following human-readable definition schedule. This table determines the price for arbitrary natural magnitudes as terminating recurrences, not just the tested values. Addition of pairs is componentwise. For body costs B_f, using a written call from a body costs the sum of the argument expression costs +(1,0)+B_f on the obtained values; the root adds one entry event. A read of a local or literal costs R=(1,0).

| Body f (actual inputs) | Exact body cost recipe; every written child in PROGRAM.json is paid independently |
|---|---|
| sgn(x) | R for subject local, then R for chosen literal sign, total (2,0). |
| mag(x) | R for subject local, then R for chosen payload local, total (2,0). |
| pack(s,m) | 2R+K(m,0) for magnitude comparison. If m=0, R+F(0); else 2R+K(s,0) and R+F(m). Impossible branch is not charged. |
| neg(x) | R for subject. On tag0, 2R+R+B_pack(1,m) (literal sign/local payload/call). On tag1, R+F(m). |
| abs(x) | R for subject then R+F(m) on either arm. |
| same_sign_sum(s,a,b) | R + (2R+A(a,b)) + R + B_pack(s,a+b), argument order sign, sum, then call. |
| sum_parts(sa,a,sb,b) | 2R+K(sa,sb); if equal, 3R+R+B_same_sign_sum; otherwise 2R+K(a,b). Equal magnitudes: R+F(0). If a<b: R+(2R+S(b,a))+R+B_pack(sb,b−a). If a>b: R+(2R+S(a,b))+R+B_pack(sa,a−b). |
| zadd(x,y) | 4(R+R+B_sgn/mag) for four calls (each has R read, R call, respective body cost), then R+B_sum_parts. |
| zsub(x,y) | R+(R+R+B_neg(y))+R+B_zadd(x,neg(y)). |
| sgnprod(a,b) | 2R+K(a,b)+R. |
| natmul(a,b,acc) | 2R+K(b,0); b=0 costs R for returning acc. For b>0 add R+(2R+S(b,1))+(2R+A(acc,a))+R+B_natmul(a,b−1,acc+a). |
| zmul(x,y) | obtain sign-product by two sgn calls and one sgnprod call: (2(R+R+B_sgn))+R+B_sgnprod. Obtain magnitude product by two mag calls, literal zero, a natmul call: 2(R+R+B_mag)+R+R+B_natmul; then R+B_pack. |
| cmp_parts(sa,a,sb,b) | 2R+K(sa,sb); if signs differ, literal empty R+F(⟨⟩) for order.0/2 chosen. Otherwise 2R+K(sa,0)+2R+K(a,b) if positive, or 2R+K(sa,0)+2R+K(b,a) if negative. |
| zcmp(x,y) | same four projection calls as zadd, then R+B_cmp_parts. |
| natdiv(n,d,q), d>0 | 2R+K(n,d); n<d adds 2R+T([q,n]); n=d adds (2R+A(q,1))+R+T([q+1,0]); n>d adds (2R+S(n,d))+R+(2R+A(q,1))+R+B_natdiv(n−d,d,q+1). |
| fix_div(sa,sq,d,q,r) | 2R+K(sa,0); if sa=1 additionally 2R+K(r,0). Normal branch costs (2R+R+B_pack(sq,q))+(R+F(r))+T([qSigned,rSigned]); adjusted branch costs (R+(2R+A(q,1))+R+B_pack(sq,q+1)) + ((2R+S(d,r))+F(d−r)) + T([qSigned,rSigned]). |
| zdiv_nz(x,y,d) | compute qr by (R+R+B_mag(x))+R+R+R+B_natdiv(|x|,d,0). Bind qr structurally. To fix_div obtain sign x via R+R+B_sgn, sign-product via two R+R+B_sgn calls and R+B_sgnprod, local d R, then each get(qr,i) at 2R+(2+β(i),0), then R+B_fix_div. |
| zdiv(x,y) | R+R+B_mag(y) then structural let; 2R+K(d,0). Zero divisor: (R+F(0))+R+T([Z_+(0),x]); positive divisor: 3R+R+B_zdiv_nz. |
| main(command) | R for subject. Binary arm obtains both tuple fields via 2R+(2+β(i),0) for i=0,1; unary uses R for the arm payload. Then R+B_selected_op. The entire purchase adds R for unary entry. |

For variable body-cost notation B_sgn/mag, substitute the actual branch's helper in written order. The table is an exact expression recurrence under the source-level paid-event profile and healthy domain, not a claim of implemented tariff instrumentation. All branch choices and hidden read/call origins are determined; model.py independently evaluates PROGRAM.json to compute exact per-input table values in RUNS-*.csv. A value already held on an intern hit still pays its reached logical construction. For left/right sign control there is no machine-side addition/subtraction on signed data, only these natural operations.

The two expensive recursive helpers are intentionally the simplest mathematical programs, not a performance recommendation. E3 lacks arithmetic primitive M and D rows; a later reviewed profile can explicitly replace their internal representation operations under checked agreement. Their present execution takes b repeated additions or at most ⌊n/d⌋ repeated subtraction steps; at b/n large the work may not fit the user grant. This is ordinary mathematical algorithmic cost, no large-run execution or host latency claim. The test range is small solely to verify arithmetic and source prices.

### 4.2 Difference-pair price recipe

PROPOSED composed schedule for canonical pairs; this is a pricing recipe, not another installed program. Use local names for intermediate obtained values, pay one read per written occurrence, a tuple position extraction `get(localPair,literalIndex)` costs 2R+(2+β(i),0) = (5,0) for i=0,1, and use lets to save results. A binary operation extracts p,n,u,v at total (20,0), a unary at (10,0), before local reads of these quantities. This is intentionally explicit; no arithmetic on raw pair is a free equivalence rewrite. If raw representatives at ingress are allowed, add one normalization cost per input and charge source checking separately. The following schedule is defined using normal E3 expression syntax and the same R/F/T,A/S/K; an assigned intermediate is a structural let, and each occurrence of its name costs R.

Define Normalize(m,n) as case analysis of compare(m,n). The body costs 2R+K(m,n), then:
- m=n: 2R+T([0,0]);
- m<n: R+(2R+S(n,m))+T([0,n−m]); m>n symmetrically (2R+S(m,n))+R+T([m−n,0]).
An ordinary call on already saved m,n adds 3R to body (two local reads + paid call). Logical construction is paid even when either field is a pooled zero or the pair hits its key; only the literal read of that zero has no C.

| Operation | Explicit proposed schedule and price after extraction (for complete entry add argument reads and entry/call R once as written) |
|---|---|
| add | calculate m=p+u, n'=n+v, each at 2R+A. Call Normalize(m,n') for 3R+B_Normalize. |
| sub | calculate m=p+v, n'=n+u, each at 2R+A. Call Normalize. |
| mul | calculate P=pu, Q=nv, R'=pv, S'=nu, each with 4R+B_natmul(a,b,0) (two local reads, literal zero, written call), combine P+Q and R'+S' each at 2R+A, then Normalize. Later proposed primitive M can give each product price 2R+M instead of recursive helper; it is not available in E3. |
| compare | calculate c=p+v, d=n+u at 2R+A each; return compare(c,d) at 2R+K. No returned pair needed. |
| negate | for canonical pair, tuple(n,p) costs 2R+T([n,p]); for raw pairs normalize the swapped result. |
| abs | for canonical pair calculate d=p+n at 2R+A, then tuple(d,0) at 2R+T([d,0]); for raw pair first Normalize. |
| divmod | convert each canonical pair to sign tag using case analysis of compare(n,0) at 2R+K, selected sign case formation R+F(mag). Call the same zdiv on those saved cases (3R+B_zdiv). Extract the two fields of the returned tuple, 10 work; each conversion back uses R for case subject and 2R+T([m,0]) or +T([0,m]) as appropriate. Form result tuple of the two canonical pairs at 2R+T([qPair,rPair]). Zero divisor branch retains the theorem's tuple result and conversion charges. |

The schedule together with the explicit source sign-helper recurrences gives a price on every reachable input. No fixed scalar operation price is assumed. The mathematical equivalence class itself has no E3 row; applying an operation to a raw representative and answering by quotient interpretation alone would not establish a paid canonical value. A future optimized pair library could exploit its known zero field; that would require its own new source program or checked semantic representation (including price and observations).

### 4.3 Proposed built-in kind price: a distinct possible descriptor

PROPOSED, **not a completed meter qualification**. A new representation has its own header sign and validated zero test, magnitude width, canonicality proof, and storage bounds. I propose an explicit simple reference pricing trial computed from *metadata only*, with a funded read-only width/size pass if required; compare both axes before Commit, and on a work refusal retain a safe width enclosure, never pretend exact deficit is known if not. Let A_w(a,b) etc. refer to the work components above as functions of natural widths rather than payloads. Use K_w even if the sign determines order, to give a predictable first review row; fixed extra terms below reserve sign/control and result shape. These are candidate reference schedule allowances; actual bounded digit operations/cursors, storage overlap and precise accounting need a separate proof. Do not claim physical time.

| Signed primitive on already obtained integers | Candidate w; c (construction) |
|---|---|
| IAdd / ISub | max(A_w(a,b),S_w(a,b),S_w(b,a))+K_w(a,b)+8; c=1+β(|x±y|). Safe magnitude width bound m+1. The row pays the safe widths/reservations of either magnitude branch, and sign/canonicalization fields; compare allowance may be unused. |
| IMul | M_w(a,b)+8; c=1+β(|xy|). Safe magnitude width a+b, sign check and canonical-zero control. |
| ICompare | K_w(a,b)+4; c=2, order case. Sign comparison can avoid magnitude scan but does not change initial fixed candidate invoice. |
| INeg / IAbs | 3a+4; c=1+a. Read a digits and sign, reserve result, emit canonical magnitude/sign. Logical construction on each reached operation, including zero and idempotent abs. |
| IDivmod when |y|>0 (b is its positive bit width) | k=max(1,a−b+1), ℓ=min(a,b), R'=5+(k+1)+b. Candidate w=D_w(a,b)+A_w(k,1)+S_w(b,ℓ)+3R'+2(a+b)+16. Exact c=5+β(|q|)+β(r) for 0≤r<|y|. The natural division width bound k and remainder bound ℓ are from DIVMOD:9; q adjustment adds ≤1 bit, adjusted remainder width ≤b; R' bounds both signed magnitudes, two sign cells, tuple header and slots. Extra work covers safe signed result reservation, magnitude adjustment and the two passes conceptually; scratch/metadata/cursor qualification is owed. |
| IDivmod divisor exactly zero | With validated zero metadata and preadmitted signed zero, proposed w=(1+a)+(1+b)+3+8; c=3 for only a new tuple of already held zero and dividend, as natural DESIGN:1967. If zero isn't seeded, either extend admission to seed it under a named descriptor or explicitly charge the signed-zero construction; do not create it free. |

For IDivmod's nonzero arm the magnitude input width can be 1 even for a positive divisor of 1; selecting zero from width alone is invalid. The proposal therefore names a validated zero flag by descriptor/input metadata, available before any payload sweep. A safe width-only refusal enclosure for single integer-result binary arithmetic is [2,U+1] construction with magnitude upper bound U above; neg/abs and compare have exact fixed c. Positive division uses construction enclosure [7,R'] (minimum sign+zero magnitudes 1+1 each plus tuple 3). Record clipped deficit image as appropriate and bind a mathematical expression with actual operand references to the reached event and available C; no claim every enclosure member attainable. Zero division branch knows its c exactly. These invoices are not adopted and require named bounds like §15.12–15.13, not mere tariff numbers. Existing natural descriptors/operations remain byte-identical, new integer operations use distinct resolved symbols.

## 5. Equal content, identity and why the choice matters

For the sign tag within one resolved declaration, θ's bijection proves: integer equality iff canonical sign and payload digits agree. Source interning of that tag and payload gives one durable key based on the actual resolved declaration, not just its display string. Case formation on a content hit pays two logical construction cells as before; no second new identity. A fresh successful temporary magnitude construction still pays its digits even if an equal natural is seeded. For a canonical pair, normalize then its two ordered component keys coincide iff mathematical values agree; canonical zero pair contains two references to natural zero, not one slot. For a raw pair, `get` can observe the fields (p,n): an unconditional interner merge of (0,0) and (1,1) changes observations. A quotient-level key may be normalized only with a checked representation/admission boundary and explicit model equality; ordinary tuple keys stay structural. Built-in proposal uses a distinct kind and canonical sign/magnitude bytes; its collision handling must preserve STORE-IDENTITY:17 and new descriptor binding. Never compare hashes alone when both contents are available.

A smaller separating control for numeric compare: case value zsign.1(2) sorts after zsign.0(1) by structural tag order, yet the integer −2<1. For pair (0,2) and (0,1), the proposed structural tuple order sorts by positive field 0 then negative magnitude 2 versus 1, opposite signed order. Neither structural order is wrong; they answer different observations. The proposed math theory's comparator explicitly returns order.0/1/2 on its own carrier. If a built-in is later adopted choose the total structural ordering's new-kind position explicitly; do not alter old relative order or pretend separate natural and signed values equal.

## 6. Complete candidate E3 program and finite evidence

### 6.1 Source program text and the admission boundary

PROPOSED `PROGRAM.json` is the complete E3 *program object* and its choice declarations/minimal literal pool. It contains 19 definitions (all with positive arity, a root and uniquely addressed sites) and 286 sites; the actual graph was generated by build.py. No implicit arithmetic on cases. The declarations are zsign/2 (tag 0 positive-or-zero, tag 1 negative), zcmd/7, plus the reserved choices. Unary main receives a zcmd case. Ordinals 0…6 select add/sub/mul/compare/negate/absolute/divmod respectively. For ordinals 0,1,2,3,6 the payload is a two-field tuple of canonical signed cases. For 4,5 the payload is one signed case. No duplicate literal pool content; input DAG may share fields and zero. All mathematical guards below are domain premises, not computed case declaration checks.

The small `CANDIDATE-START.json` is generated by make_start.py for zcmd.6(⟨Z_-(5),Z_-(2)⟩) and a plainly sufficient grant (10000,10000) relative to the tested model. Its result is (Z_+(3),Z_+(1)). It illustrates the intended E3 envelope, one input offer and unary entry, natural pooled content, exact case count, deduplication and builtin pool. **Named PIEnvelope assumption:** E3-a keeps unlisted prior reader/context fields from PI 15 and 19–31, and exact descriptor bytes and installed image are unlisted here. Only names/structures actually supplied by E3-a have source authority. The ancillary offer/context/admission-map spellings in this sample are candidate bindings for the reviewer to replace/check against the independent full reader contract; they do not establish admitted input, actual descriptor, record-byte identity or a real purchase. E3-a line 9 gives the descriptor digest in prose; no descriptor bytes were acquired. No linked-exact wire record is claimed. Actual admission or reference execution of this envelope is NOT RUN.

Source tree notation below is a readable account of all declarations; `ifcmp(a,b,L,E,G)` is **only notation** for case_of(compare(a,b),order), with written (0,L),(1,E),(2,G) arms, no else. Every branch is present in the JSON (the notation uses case_of, not a new primitive). `none` in impossible natural comparisons is a selected admitted literal, not a run failure. `tag` builds an ordinary case; actual source sites pay their own prices. `let` is actual E3 structural form. `pi_0,pi_1` are get(t,0), get(t,1). A view notation `Z_±` constructs a case, never a free literal except as explicitly sourced from initial input. The program is fully expanded, not metanotation at execution; all prim children are written local/literal or permitted call/primitive forms. For example the E3 direct/leading-let analysis operand screen (line 112) is checked across every definition by validate().

```text
sgn(x) = case x of zsign.0(p) => 0 | zsign.1(n) => 1
mag(x) = case x of zsign.0(p) => p | zsign.1(n) => n
pack(s,m) = ifcmp(m,0, none, Z_+(m),
                         ifcmp(s,0,none,Z_+(m),Z_-(m)))
neg(x) = case x of zsign.0(p) => pack(1,p) | zsign.1(n) => Z_+(n)
abs(x) = case x of zsign.0(p) => Z_+(p) | zsign.1(n) => Z_+(n)
same_sign_sum(s,a,b) = pack(s,add(a,b))
sum_parts(sa,a,sb,b) =
    ifcmp(sa,sb,
      ifcmp(a,b,pack(sb,sub(b,a)),Z_+(0),pack(sa,sub(a,b))),
      same_sign_sum(sa,a,b),
      ifcmp(a,b,pack(sb,sub(b,a)),Z_+(0),pack(sa,sub(a,b))))
zadd(x,y) = sum_parts(sgn(x),mag(x),sgn(y),mag(y))
zsub(x,y) = zadd(x,neg(y))
sgnprod(a,b) = ifcmp(a,b,1,0,1)
natmul(a,b,acc) = ifcmp(b,0,none,acc,natmul(a,sub(b,1),add(acc,a)))
zmul(x,y) = pack(sgnprod(sgn(x),sgn(y)),natmul(mag(x),mag(y),0))
cmp_parts(sa,a,sb,b) =
    ifcmp(sa,sb,order.2(empty),ifcmp(sa,0,none,compare(a,b),compare(b,a)),
          order.0(empty))
zcmp(x,y) = cmp_parts(sgn(x),mag(x),sgn(y),mag(y))
natdiv(n,d,q) =
    ifcmp(n,d,tuple(q,n),tuple(add(q,1),0),natdiv(sub(n,d),d,add(q,1)))
fix_div(sa,sq,d,q,r) =
    ifcmp(sa,0,none,tuple(pack(sq,q),Z_+(r)),
                 ifcmp(r,0,none,tuple(pack(sq,q),Z_+(r)),
                                tuple(pack(sq,add(q,1)),Z_+(sub(d,r)))))
zdiv_nz(x,y,d) = let qr = natdiv(mag(x),d,0); fix_div(sgn(x),
                       sgnprod(sgn(x),sgn(y)),d,pi_0(qr),pi_1(qr))
zdiv(x,y) = let d=mag(y);
            ifcmp(d,0,none,tuple(Z_+(0),x),zdiv_nz(x,y,d))
main(command) =
    case command of
    zcmd.0(p) => zadd(pi_0(p),pi_1(p))
    zcmd.1(p) => zsub(pi_0(p),pi_1(p))
    zcmd.2(p) => zmul(pi_0(p),pi_1(p))
    zcmd.3(p) => zcmp(pi_0(p),pi_1(p))
    zcmd.4(p) => neg(p)
    zcmd.5(p) => abs(p)
    zcmd.6(p) => zdiv(pi_0(p),pi_1(p))
```

**Proof of source program correspondence on canonical signed inputs.** sgn and mag read the selected case's tag/payload; their returned natural signs are 0/1. pack compares the magnitude with zero, always entering the equality or positive arm, never the < arm. It therefore enforces unique zero, choosing one of both signs only when positive magnitude. neg and abs select the correct branch, call pack when needed and preserve canonicality. sum_parts calls only a same-sign addition or a magnitude subtraction whose larger operand was selected by comparison; equality constructs the positive zero. Consequently zadd/zsub compute the formulas in §3. cmp_parts compares signs in the correct orientation, returns a separately constructed order case for differing signs, and reverses natural comparison for both negative. There is no reliance on structural case order.

**Termination and multiplication invariant:** on every natmul(a,b,acc) entry, the eventual answer is acc+a·b. At b=0 return acc; at b>0 the next values (a,b−1,acc+a) have the same sum and strictly smaller b. Therefore the written call chain terminates mathematically on finite naturals with sufficient fuel, and produces ab from zero accumulator. sgnprod compares signs; pack ensures product zero canonical.

**Termination and division invariant:** for d>0 let original dividend N=d·q+n at every recursive call natdiv(n,d,q), initially q=0, n=N. If n<d return (q,n) with correct remainder. If n=d then N=d(q+1)+0, return (q+1,0). If n>d, replace by n−d and q+1, preserve equality and strictly decrease n (at least one). Thus terminating Euclidean natural division on the paid completed route. The guard in zdiv ensures this helper is entered only on d>0. fix_div uses the two sign/remainder cases proved in §3; zero and all returned signed magnitudes are canonical. The zero-divisor branch returns constructed Z_+(0) and the original reference from the local x; the candidate source charges that wrapper's case formation, unlike a possible atomic new kind returning an already admitted signed zero. main simply dispatches to the appropriate function and acquires one or two arguments by the stated positions.

**Every operation's run condition:** adequate paired fuel, valid identity and input sort, stable descriptor, successful mandatory publications, and the written profile's structural conditions. Calls always obtain argument positions afresh; repeated use of a value has separate paid read sites. The model checks distinct earlier producing event origins within each written call and globally across the run (E3-a/b/c:26,65). The model counts logical activations including recursive calls; it does not assert physical frames or native stack depth, tail-jump release, cleanup, record equivalence or performance. In particular the general recursion policy outside this E3 root program has different open design decisions (§15.10); the recursive arithmetic here is a mathematically proved ordinary root-helper program *candidate*, not a license for arbitrary recursive coverage or a new adopted primitive. The proof only covers admitted complete starts on this domain; an insufficient grant yields a stop, not a false mathematical answer.

### 6.2 Desk evidence and exact counts

INFERENCE from the bounded execution of our own stdlib model, not the project's evaluator. All ten inputs matched SHA; all 19 definitions passed independent scope/tree/arity/source-kind/B14 checks over 286 sites. Every candidate input value is constructed by the mathematical encoding in the desk model, treated as admitted initial input for pricing, not formed for free during a run. It is not claiming a user-facing sort checker. At each paid event, model.py evaluates the actual JSON graph, binds the local occurrence's resolved name, computes a natural/reference result, sums the E3 price, checks distinct earlier call origins, and counts constructor/primitive content hits/misses in a mathematical store. Distinguish logical interned set from any physical implementation.

The independent mathematical oracle uses Python ordinary signed +,−,×, comparisons, unary −, abs, and divmod(x,abs(y)) with q adjusted for negative denominator; it treats y=0 as our proposed totalization, not existing signed behavior. All 61^2 ordered pairs for each of five binary operations plus all 61 input values for each unary operation were used. Exact E3-style debit is per complete candidate run with entry included. No pooling of repeated runs. No native checks, grant shortage controls or wire claims.

| Candidate operation | Runs | Work total | Construction total | Paid total | Max W per run | Max C per run |
|---|---:|---:|---:|---:|---:|---:|
| zadd | 3,721 | 693,602 | 49,555 | 168,643 | 213 | 15 |
| zsub | 3,721 | 846,834 | 64,439 | 211,526 | 287 | 21 |
| zmul | 3,721 | 7,532,145 | 738,970 | 791,112 | 4,317 | 458 |
| zcmp | 3,721 | 333,020 | 18,606 | 122,795 | 128 | 6 |
| neg | 61 | 2,512 | 244 | 703 | 74 | 6 |
| abs | 61 | 737 | 122 | 427 | 13 | 2 |
| zdiv | 3,721 | 1,657,151 | 135,061 | 346,294 | 3,537 | 325 |

Totals: **18,727 / 18,727 passed**; 1,641,500 paid events, W=11,066,001, C=1,006,997; 238,639 logical activations, 7,381 lets, 235,543 analyses, 468,407 earlier distinct paid call positions. Constructed content matched an already held mathematical key 123,390 times and installed a new key 180,605 times. All reached charges remain in the total.

The full per-input results and prices are in RUNS-01-zadd.csv through RUNS-07-zdiv.csv; RUN-LEDGER.json lists the order and exact reassembled bytes/hash. partition.py reproduced the unsplit 18,727-row CSV byte for byte by removing only repeated headers. RESULTS.json has all counters. The root Dot independently checked **all 18,727 CSV rows** against the arithmetic oracle, including nonzero Euclidean identity and remainder range and proposed zero edge, all agreed. This is separate desk verification of the result, not an independent native run.

Separate representation checks on redundant difference pairs: for each integer −30…30 test four equivalent representatives obtained by adding 0…3 to both fields; canonical normalization preserves value, sign and unique form. For each ordered pair test all 16 representative combinations. All 59,536 combinations of representative pairs passed all six tests: plus, minus, product, comparison, equality, Euclidean divmod, i.e. 357,216 binary assertions. The 732 unary assertions cover normalization, negation and absolute value on these representatives. A proposed built-in representation's result size rule was checked on the 11,163 sum/difference/product outcomes for canonical sign/magnitude; no new built-in implementation ran. The universal arguments are by the proofs in §2–3, not a generalization license from the finite panel.

The direct cost totals make the tradeoff plain even before real speed measurement. Repeated addition in this purposely simple source implementation consumes much more modeled work than signed addition; exact mathematical correctness is not enough to select a faster representation. A reviewed later natural multiplication/division row would change execution costs and evidence; it cannot be substituted invisibly into an existing E3 program/descriptor.

### 6.3 Explicit omissions/what is owed

The proposed new integer kind and all candidate atomic tariffs are design sketches with mathematical width/result bounds and named physical qualification obligations, not built semantics. The complete source-level program is supplied using known E3 forms; actual PI envelope acceptance/descriptors, cut behavior, exact canonical record streams, executable/runtime implementation, independent reader checking and production qualification are not run. The price comparison in §4.2 is a precise proposed schedule, not a second installed program. Canonical signed input/result literal checks are independently owed as mathematical theory conditions, not implemented by primitive declaration checks. The model is neither a compiler nor proof of actual E3 artifact availability. These are the limits of PARTIAL.

## 7. Fractions (one-page design sketch)

PROPOSED mathematical carrier ℚ as pairs (p,d), p an integer of the chosen canonical carrier, d a positive natural. Equality is cross multiplication: (p,d)~(r,e) iff pe=rd. This is an equivalence relation because d,e>0 and equals equality of rational values; transitivity also follows by cancellation of the common positive middle denominator. The unchecked raw representation has infinitely many spellings (e.g. (1,2) and (2,4)). Normalization is g=gcd(|p|,d)>0, (p/g,d/g), with denominator positive and sign on p exclusively. At zero g=d gives (0,1), the sole canonical zero. Euclid's gcd recursion uses nonzero natural division with remainder and strict decrease of the second operand until zero; gcd invariant follows from common divisors of n,d equaling common divisors of d,n−dq. Divisions by g are exact, positive; Euclidean integer quotient is correct whenever remainder is zero, so there is no signed rounding ambiguity during normalization.

Proof of unique reduced representative: if pe=rd with reduced (p,d),(r,e), p=0 forces r=0 and d=e=1. Otherwise signs agree. Coprimality gcd(|p|,d)=1 and d divides |p|e imply d divides e (Bezout or Euclid's lemma). Likewise e divides d; positive denominators force equality, then numerators equal. Thus canonical structural content coincides with rational mathematical equality relative to that fixed representation and declaration; a raw pair quotient still does not license merging arbitrary tuples or memo keys. Existing natural/byte/tuple/case rules remain untouched.

For q=p/d, t=r/e define add/sub as (pe±rd,de), mul (pr,de), compare by pe vs rd (positive denominators), negate (−p,d), abs (|p|,d); normalize each returned fraction. Division by t≠0 is (pe,dr), then if denominator negative move the sign to numerator and normalize. Rational division returns a fraction, not signed Euclidean quotient/remainder. For t=0 no rational inverse exists; propose distinguished option.none for this separately named mathematical/library operation, or a guarded checked theory operation over nonzero divisor sort. Do not change natural/signed divmod zero-edge decision. Reject d=0 at a mathematical literal check or choose a separately explicit option-producing helper; never silently treat it as an integer.

Price now by composed integer/natural source events and normalization. Each cross multiplication, sum, exact quotient and repeated gcd step has its own paid work/size/construction and actual input/read/call occurrences; construct the final ordered two-slot tuple at T and charge all intermediates. Thus reusing N/D/M mathematical arithmetic does not give zero hidden gcd cost. E3's recursive natural helpers are a baseline proposition, not a qualified rational library. A new atomic rational kind would introduce potentially more complicated header width bounds, temporary products and normalization, canonical bytes, equality and gcd tariffs; no fixed primitive rate proposed until measured source need. Prefer the normalized theory-defined carrier and named operations first, only when the SRE or mathematical workloads justify exact fractions per DESIGN:2336. If a later proof shows a raw representative useful for an algorithm, treat it as a separate representation with explicit permitted observations and normalization, not as equality of all tuple contents.

## 8. Recommendation and the owner's decision

**Recommendation:** adopt, if the owner approves, a small sign-tag theory/library and its canonical invariant, explicit conversion to/from natural where defined, compare and Euclidean divmod with the total zero branch (or a separately named nonzero guarded operation). Keep the pair quotient theorem as an abstract model and testing oracle. Implement/use canonical sign tags with existing four values kinds; no compiler change required for the mathematical source candidate, though actual E3 admission, theory-sort boundary, descriptor and review are owed. Use the proposed integer operations as theory names instead of changing natural semantics. This is a reversible library choice and compatible with later mathematical representations; no owner decision is asserted here.

The reason deciding it is **unique content without changing the store**. Compare costs at small sizes: a tag constructor pays two cells vs a two-slot pair's three, and one magnitude key rather than two child slots/root positions. Magnitude construction itself still pays its own cells and a new sign-tag wrapper is not free. Actual source debit for binary arithmetic includes many reads, tag analyses, calls and natural operations; the design gives a checkable cost baseline, not a speed claim. A built-in can later compress several steps into a separately priced atomic event but must preserve the meaning and licensed observations of its caller; no optimizer is authorized to erase existing source charges. Cost now: implement checked literal/result invariants, expose/test library names, review all cases and new meaning manifest entries; keep old exact evaluators. Cost later: if built-in justified, choose kind order, encoding and tariffs, prove representation agreement, migrate only under explicit owner-approved new descriptor and reviewed source/compiled evidence. Do not rewrite old records or their hashes.

**Owner question:** choose (A) sign-tag library and canonical checked sort, (B) normalized pair library (better if pair algebra itself is needed), or (C) new built-in integer kind now (larger semantic and transport change); my lean A. Separately choose Euclidean division with positive remainder and total (0,x) zero edge (my lean, aligned with natural), or an option/guarded nonzero-only mathematical operation. Names distinguish these from old divmod.

**What would change my mind:** a real first-reader mathematics workload demonstrates unavoidable dominant overhead from representation wrapping/recursive natural work in a qualified ordinary profile, and an independently proved atomic signed representation and tariff actually preserves declared value/observation promises at a meaningfully lower cost. Measure a fixed set of equal signed arithmetic programs and outputs, including negating zero, near cancellation, mixed sign division and exact two-axis prices; compare source programs on the same allowed mathematical questions, and validate installed compiler/reference evidence before changing kind. The finite model indicates where to look, not a measured host advantage. If proofs repeatedly need quotient normal forms rather than signs, choose B in the theory layer without changing the interner.

No new mathematical result is claimed. The conditional recommendation respects the adopted value-kind decision and makes the potential reopening explicit.


## Supplement: direct price cross-check

An additional independent mathematical recurrence in price_formula.py follows the paper body-cost formula, without reading the generated definition graph. Its first transcription omitted two helper work reads for the same-sign addition branch, giving W178 instead of W180 on (−30,−30). The graph and frozen panel were left unchanged; correcting the paper recurrence to include those two reads gave **18,727 / 18,727 exact W,C pairs agreeing** with the graph evaluator. PRICE-CHECK.txt and COMMANDS.md give the final result and revision. This is a useful smallest price separator, not an evaluator bug or real native replay.

Selected exact model rows (entry included):

| Candidate | Value | (W,C) | Paid events |
|---|---|---|---:|
| zadd(1,−1) | Z_+(0) | (86,6) |34|
| zmul(0,−1) | Z_+(0) |(196,12)|53|
| zdiv(−5,−2) | (Z_+(3),Z_+(1)) |(492,37)|104|
| zdiv(−5,0) | (Z_+(0),Z_-(5)) via proposed total edge |(53,7)|20|

