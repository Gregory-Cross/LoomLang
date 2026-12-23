# Extracting and walking bit sets: exact proposed row arithmetic

**SOURCE.** 0273 REPORT §3 derived the E3 Add/Sub/Compare/Get/tuple/case tariffs and proposed imported BITWISE/SHIFT rows; §2 proves the finite digit interpretation, §6 proposes index-low. These supplied bytes are the only prior delivery used. Neither BITWISE nor SHIFT nor width nor index-low belongs to current E3. E3 alone would need ordinary helper definitions for these operations; their implementations and costs are not supplied, so no invented current-E3 price. "Now" below means the source's proposed BITWISE/SHIFT tariffs added to the E3 paid-form model; "later" means adding the explicitly new width and index-low rows, not installed performance.

Let B(x)=β(x), a=B(x), b=B(y), m=max(a,b), p=B(2(a+b+2)). SOURCE E3-b and the admitted trial pages give precise pair functions:

| P | W | C |
|---|---:|---:|
| Add(x,y) | a+b+3(m+1)+4p | B(x+y) |
| Sub(x,y) | a+b+a+2(m+1)+4p | B(max(0,x−y)) |
| K=Compare(x,y) | a+b+4+4p+2m[a=b] | 2 |
| A=AND(x,y) | a+b+min(a,b)+4p+2(m+1) | B(x AND y) |
| X=XOR(x,y) | a+b+m+4p+2(m+1) | B(x XOR y) |
| H=SHR(x,y) | a+b+2R+4B(2(a+2))+b[b≤B(a)] | max(1,a−y) |
| Q=width(x) | 1+B(a) | B(a) |
| I=index-low(x) | a+B(a)+4B(2(a+2))+2(a+1) | B(index-low(x)) |

Here R=max(1,a−L_b), L_1=0, L_b=2^(b−1) for b≥2. For index-low use the proposal in 0273 §6 with sentinel a if x=0. It reserves R'=B(a) for the answer, four numeric fields p'=B(2(a+2)), and scheduled two scans bounded by 2(a+1) as in the supplied proposal; this guarantees a safe logical bound on the positive and zero paths, not actual physical cost. The result width is not determined from a alone on this new row: take work hold, funded digit pass, exact size, construction check, full hold, emission/Commit. A CTZ-style machine instruction on one digit is not a whole arbitrary-width natural theorem. Keep the header-only width row separate.

## Four candidates for the same positive-domain helper

Given x>0, let i be the lowest nonzero bit. There is q≥0 with x=2^(i+1)q+2^i. Then
    x−1=2^(i+1)q+(2^i−1).
The high digits agree, x's position i differs, and all lower positions differ. XOR is therefore 2^(i+1)−1, while x AND (x−1) is x−2^i. The first has width i+1 also when i=0. Hence
    i = width(x XOR (x−1))−1,
    singleton = x AND (x XOR (x−1)) = 2^i.
The second expression gives a singleton if desired; its width−1 is the same index but incurs an extra AND. These are natural-only identities; no signed negation, fixed machine width, or high bound shift is needed. If x=0 guard before using them; direct index-low's defined sentinel is width(0)=1, and the positive-domain formula cannot be used without that guard. Future if a caller wants only the remaining set, x AND(x−1) clears the bit in two primitives, no width query.

**PROPOSED source-like bodies**, equal result and common entry/caller bookkeeping excluded for helper-only comparison:
    old B(p,j): if Compare(AND(p,1),0)==equal then
                   B(SHR(p,1),Add(j,1))
                else j
    lowX(x): let t=Sub(x,1) in Sub(width(XOR(x,t)),1)
    lowSingleton(x): let t=Sub(x,1) in Sub(width(AND(x,XOR(x,t))),1)
    lowDirect(x): index-low(x)

Old B called with (x,0) as already obtained parameters; the caller would separately pay the extra literal-zero position when constructing that argument. New helper cost excludes common call/entry, includes operand reads and distinct written primitive argument positions; no installed exact AST schedule claim. In lowSingleton the chronological local x read may precede the XOR; our fully funded sums do not depend on that order. Proof for old B: cursor is x shifted by j, so low bit equals x's digit at j, successive tests terminate at i. For all candidates stopping/cleanup is not part of this funded cost comparison.

Write r=(1,0), P the row pairs above. Let t=x−1, z=2^(i+1)−1, p_j=floor(x/2^j), e_j=p_j mod 2. Then exact ordinary pair sums for these helpers:

    B = (3(i+1)+5i+1) r
        + Σ_{j=0..i}(A(p_j,1)+K(e_j,0))
        + Σ_{j=0..i−1}(H(p_j,1)+Add(j,1))
    X = 5r + Sub(x,1)+X(t operands x,t)+Q(z)+Sub(i+1,1)
    Singleton = 6r+Sub(x,1)+X(x,t)+A(x,z)+Q(2^i)+Sub(i+1,1)
    Direct = r+I(x).

B has 4i+2 primitive events, 12i+6 all paid events; X 4 primitives, 9 paid events; Singleton 5 primitives, 11 paid events; Direct 1 primitive, 2 paid events. X is the smallest fixed four-primitive expression of the candidates that uses only width plus existing proposed binary natural rows; direct has one operation under an entirely new row. No theorem claims global shortest expression over arbitrary new primitives, alternative source terms or special runtime facts.

| x | i | B W,C | Width-XOR W,C | Singleton W,C | Direct W,C |
|---:|---:|---:|---:|---:|---:|
|1|0|51,3|76,4|100,5|19,1|
|2|1|157,8|89,6|118,8|27,1|
|16|4|523,33|129,15|177,20|37,3|
|128|7|979,69|165,22|232,30|51,3|
|255|0|76,3|151,11|200,12|51,1|

Finite panel 1..255: Width-XOR W lower versus B 127, higher 128, equal 0. Aggregate work/construction B 51,964/3,190; X 36,738/3,035; Singleton 48,966/3,537; Direct 12,001/333. Direct strictly lower W than X on all 255, but that is the selected proposed row and not a free compiler substitution. Its mean cost and proof depend on funded scan and header/record evidence; no owner decision. Recommendation: adopt width as a useful total header operation independent of set walking; consider index-low only as a separate operation with its own soundness and cost review if extraction remains important. The alternative singleton is dominated by X for the index task (extra positive AND and one read because same result width); useful only when the singleton is needed for another consumer.

## Complete ordered walk, and density

Fix set positions i_1<…<i_k<n. Input representation is an already obtained immutable mask x=Σ2^i or an already obtained case cons-list of the same labels; task returns a new list of the labels, identical ordering and representation. This deliberately does not include building the input or callback processing. Both produce fresh list formation prices even when content hit; nil is a rooted literal. The output list uses list.1(tuple(head,tail)), nil list.0(empty). Choice analysis is structural and adds no logical debit. Caller top and input acquisition common and excluded.

    walkList(s) = analyze s:
        nil → nil
        cons payload → cons(Get(payload,0), walkList(Get(payload,1)))
    walkMask(x) = if Compare(x,0)==equal then nil
        else let t=Sub(x,1) in
             let i=Sub(width(XOR(x,t)),1) in
             cons(i,walkMask(AND(x,t)))

Correctness: list case recurs on tail and prepends existing label. Mask step extracts i_j and removes exactly that bit (identity above). Pop count decreases by one; induction returns the same ordered list. These are mathematical finite definitions; the test never creates a large chain or executes native. Pending result formation is explicit, so no claim of self-tail stack elimination.

For list, let L_W=2+Σ_j(19+B(i_j)), L_C=5k. Derive nonempty W as one subject read, two Get payloads (each two operand reads plus 3 work), one recursive call, tuple W=B(i_j)+4 and case W=3, and C=3+2. Nil reads subject and literal (2,0). Paid count 10k+2.

For mask, define x_j=Σ_{s=j..k}2^(i_s), t_j=x_j−1, z_j=2^(i_j+1)−1, x_{k+1}=0. The exact pair is

    M = (3,0)+K(0,0)
        + Σ_j[(18+B(i_j),5)+K(x_j,0)+Sub(x_j,1)+X(x_j,t_j)
                      +Q(z_j)+Sub(i_j+1,1)+A(x_j,t_j)].

Common top acquisition excluded for both. Eleven paid reads/call per nonempty branch, 2 formation events, 6 primitives, and base 4 paid events. Every added primitive has positive W; even subtracting one from the list's per-element fixed cost leaves strictly positive gap. At k=0, M_W=3+K_W(0,0)=27>L_W=2 and M_C=2>L_C=0. Every nonempty step adds Compare C=2 and positive canonical natural constructions, so M_C>L_C also for every k. **INFERENCE: no density at which this complete mask walk is cheaper on either logical price axis**, even k=n. This is a mathematical conclusion about the named tariffs, source and complete same-output task, not about physical bitset iteration generally. It does not mean bitsets never buy cheaper intersections or membership queries. Direct I alone reduces extraction costs but still incurs a positive scan and a remaining-set step in this comparison.

Construction of the *initial representation* is a different question. If existing label references and rooted nil already held:
- mask C=a=B(x), for nonempty highest label a−1;
- tuple-of-label references C=k+1, or cons-list C=5k (tuple header+2 slots, case header+slot for each).
- mask is strictly cheaper to construct than tuple iff a<k+1, i.e. k>(a−1), or density k/n>(a−1)/n; when a=n it takes k=n. Against cons-list iff k>a/5, density >a/(5n).
- if labels themselves must first be constructed, add Σ B(i_j) to either list side under the stated per-label logical construction, not if pooled. For uniform label width b, tuple threshold k>(a−1)/(b+1); actual labels vary, so use their exact sum, no universal n-only threshold. Building a mask from individual labels rather than obtaining it as given also requires priced operations, not just one direct mask formation; this initial C comparison is only when each representation is supplied by a construction with those charges.

These are logical construction invoices, not actual live bytes: reference width, pooling, node backing, allocator and temporary holds are separately unknown. If physical values are compared, a mask with a bits and a compact array of k fixed b-bit labels has ideal payload crossover a<kb, hence density k/n>a/(nb), before tags/slots/length and sharing. No actual physical storage claim.

| n,k and label positions | a | Mask walk W,C | Cons walk W,C | Initial mask C / tuple refs / label-plus-tuple |
|---|---:|---:|---:|---:|
|16,2 lowest |2|329,30|42,10|2/3/5|
|16,2 highest|16|869,112|48,10|16/3/11|
|16,8 lowest|8|2211,253|172,40|8/9/27|
|16,8 highest|16|3377,463|186,40|16/9/41|
|16,16 all|16|6652,850|356,80|16/17/67|
|64,2 highest|64|2401,360|52,10|64/3/15|
|64,64 all|64|75526,11308|1540,320|64/65/387|

DENSITY.jsonl fixes n and k as specified before evaluation and uses only exact width/row arithmetic; it is not a graph search or runtime workload. Same density but opposite positions changes numeric width and costs. The reviewer statement "average set has about two members" is supplied as a prompt premise, not independently sealed evidence. Conditional on that average, ordinary enumeration/ordered walks at small k give little reason to choose mask representation for this tariff. The high-label two-member example shows why density and position distribution matter. 0273 actually reports 0/1303 mask W wins, B best among tested masks and even counterfactual index-low total W 5,181,501 versus raw 3,221,400; that data compares existing small panels, not this new width substitution or larger graphs. No new claim of search performance, algorithm discovery or solver research. One cannot derive a large-graph result from the reviewer average, and width cannot justify changing an existing descriptor's paid operations.
