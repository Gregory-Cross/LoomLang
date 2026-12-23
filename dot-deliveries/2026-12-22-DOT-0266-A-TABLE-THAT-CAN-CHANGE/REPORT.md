# 0266 · Persistent finite-function library — PARTIAL
**Verdict:** source-model deliverables complete for a fixed-domain natural-key, natural-value sparse radix trie. The 64-entry start computes 2576, 2,000 randomized sequences (301,131 operations) agree with a dictionary, a separate explicit-site interpreter agrees on both axes for the first six sequences, and an exact worst-component recurrence agrees with exhaustive width-2 checks. **PARTIAL:** installed E3 descriptor bytes and execution by installed reference/native evaluator were not supplied/run. These are desk derivations and author-side Python controls, not admission or an installed library. INPUT_BINDINGS.json binds all 18 public inputs.

## Price and scope boundary
SOURCE · compiler/m2/editions/E3/EDITION.md, E3-a/E3-b: a3b-pair proposes 25 rows; analysis, transfers and lets are structural. Natural contribution is bit length (zero width 1), compound contribution one. Tuple price W=sum contributions+j+1,C=j+1; case W=h(payload)+2,C=2; inside Get returns selected reference W=2+bits(i),C=0; compare gives an order case, with full width-dependent price even at early digit difference. reference/ocaml/PROGRAM-INPUT.md “Case analysis and rules” and docs/spec/evaluator/{ADD,SUB,COMPARE,GET,LENGTH,TUPLE,CASE,ANALYSIS,MATCH,UNMATCHED,CALL,LET,RESULT,OUTCOME,OBSERVATION}.md provide candidate meaning, ordered paid prefix, failure vs return. No native timing follows.
SOURCE · docs/spec/evaluator/TUPLE.md “Equal content: the interning rule lives here”: “Equal contents share one node” and “A construction pays on every occurrence, even if its content is already interned”. CASE applies unchanged. docs/design/DESIGN.md §2.5 distinguishes the store graph of interned values and node identity. Physical allocation and observed prices are distinct.

PROPOSED · fixed width w keys in [0,2^w), one correct descriptor D(w) containing decreasing split powers 2^(w−1),…,1 in a chain. Supplied in input, or built once by doubling and prepending. Natural values width ≤b. Without b no worst price depending solely on n,w exists: even emitting Some(v) costs b+2 work. Scope is sufficient grants/no interruption and valid tree/descriptor/in-range keys; out-of-domain access requires a wrapper validating key by Compare against 2^w and descriptor separately. Defaults outside invariants do not promise malformed-input behavior.

## Four constructions and symbolic costs

PROPOSED · n entries, w=ceil(log2(n)), b=8, covering 0…n−1. Change means replace existing value (not insert/delete). External argument production excluded equally, internal calls included. Q_z=4z+4+4 bits(4z+4), S_z=5z+2+4 bits(4z+4) upper-bound Compare/Sub work when widths ≤z. Numbers for nontrie are schematic conservative **upper budgets** for these stated code patterns, not measured or exact maxima; trie upper budgets derived below. Large examples purely symbolic.

1. Sorted persistent list: empty | cell(key,value,tail). Search empty→none; less→none, equal→some(value), greater→tail call. Change follows route reconstructing prefix. At most n comparisons, a=22+Q_w per cell bounds call, reads, getters and compare. Replacement adds w+b+20 per rebuilt cell (tuple slots, reads, tag). C≤8n+2 (compare2, tuple4, case2); lookup C≤2n+2. Canonical but linear.
2. AVL balanced search tree: Empty | Node(key,value,L,R,height). Search empty, less→L, equal→value, greater→R. Change copies search path retaining height; no rotations. Insertion/deletion additionally rebalance: compute h=max(hL,hR)+1, compare heights. Left-heavy by 2: when L.left ≥ L.right height right rotate N(k,v,N(l,u,A,B),C)→N(l,u,A,N(k,v,B,C)); otherwise rotate L left first then right rotate. Mirror for right-heavy. Deletion with two children takes least key in R as successor then removes it from R; zero/one child returns other child. Recompute heights per changed node. All cases use tag branches, Compare and Add, no new primitive. Min nodes N(h)=1+N(h−1)+N(h−2), doubling at least every two levels, hence height≤2bits(n). Search budget a per level+b+5, change ≤a+2w+2b+50 per level (re-read preserved fields, five-slot tuple, tag), construction 10 per level (Compare2+tuple6+case2). Rotation costs not in change numbers; no executable AVL here. Good for unbounded sparse keys; history-dependent shape.
3. Sparse range trie: empty tag, leaf value at exponent zero, branch tuple (left,right) otherwise. Empty is collapsed, not full allocated subtree. Compare k to H, subtract on right, descend; canonical fixed width and scale with w rather than n. Full definitions below.
4. Dense two-level wide tuples: row width r=2^ceil(w/2), r2=ceil(n/r) rows, option cells for holes. When valid coordinate pair (row,col) is already supplied, two Gets select the cell. Change forms option and copies row/root using fixed-arity Tuple sites and Gets of old positions. No variable-arity Tuple primitive. Budget per copy old position 4+bits(i) (local, literal, Get), add tuple headers, slots and new option. Coordinate conversion from natural k is NOT free: tail loop compare/subtract r and increment row by Add1, ≤r2 subtractions, add ≤r2*(Q_w+S_w+A_w+20)+Q_w+10 W and compare/sub/add construction, A_w=5w+3+4bits(4w+4). Values below exclude conversion. Excellent lookup if shape and coordinates suit domain, costly update.

|n symbolic|family|lookup W/C upper|change W/C upper|
|--:|--|--:|--:|
|100|sorted list|7813/202|11313/802|
|100|AVL|1105/30|2225/142|
|100|trie|733/38|1653/113|
|100|wide coordinate-ready|18/0|340/27|
|10,000|sorted list|1060013/20002|1480013/80002|
|10,000|AVL|2981/58|5613/282|
|10,000|trie|1958/122|4271/316|
|10,000|wide coordinate-ready|24/0|3360/211|
|1,000,000|sorted list|134000013/2000002|182000013/8000002|
|1,000,000|AVL|5373/82|9613/402|
|1,000,000|trie|3407/233|7313/568|
|1,000,000|wide coordinate-ready|30/0|37165/2005|

INFERENCE · Choose trie for shared history-independent bounded-key maps, AVL if width disproportionately large, dense tuple for fixed coordinate-addressed arrays. Trie only is executable candidate here. Work/construction orderings cross; not physical timings.

## Canonical shape
INFERENCE · decode(empty)=∅; decode(leaf(v))={0↦v} at w=0; decode(branch(L,R))=decode(L) union shift by 2^(w−1) of decode(R). Domains disjoint. Width zero map determines unique empty or unique value leaf. For w>0 restrictions force unique halves; induction gives unique child content. If both empty, representation is exactly empty, otherwise exactly branch. Thus insert permutations yield identical content for fixed w and valid descriptor. No equality across different domains/widths. AVL smallest counterexample n=2: insert 0 then 1 gives root 0/right 1, reverse gives root1/left0. Both AVL-valid; n=1 unique. Sorted list and fixed-shape dense array are canonical if sorted/padded holes unique; arbitrary padding or row shape breaks that. Interning permits shared reference within one store, not cross-process pointer equality. Noncanonical different content doesn't prove different finite functions. No cheap semantic arbitrary-map equality operator is exposed by E3 here.

## Complete candidate library and induction
PROPOSED · library.py supplies readable definitions as AST; generator emits START-64.json with 17 definitions, 282 written occurrence IDs, all declarations, pool values, scope and unary root. Only E3 local, literal, case, case_of, let, call, tuple, compare/add/sub/get. Helpers left/right, join, lookup, set, insert, change, remove, walkAcc, walk, countFold, sumFold, count, sum, build, alter, main. lookup calls in last position; remove/insert/change call set last after branch. set recursive descent must rebuild ancestors and is not tail as written (explicit reconstruction list could tail-call with extra allocations). walkAcc completes right before last-position left; folds/build/alter tail call. No physical stack or optimization guarantee. Option.0(empty) absent; option.1(value) present even at value zero.

INFERENCE · For finite map f=decode(T):
- lookup(T,D,k)=None if k∉dom f else Some(f(k)). Empty immediate absence; leaf at w=0 immediate value. Compare selects only possible side then shift right; induction gives desired value.
- set(T,D,k,Some(v))=canonical(f[k↦v]); set(...,None)=canonical(f without k). At w=0 exact leaf/empty. At branch recursively edit one half only, sibling preserved; join collapses only both empty. Absent path traverses virtual empty children and descriptor exponent decreases. Remove=set(None), idempotent content on absent (not free).
- insert(T,D,k,v)=f if present else f[k↦v]; change(T,D,k,v)=f[k↦v] if present else f. Lookup then one branch; follows prior two lemmas. Intentionally not upsert; set(Some) implements upsert.
- walkAcc(T,D,a,z)=increasing pairs (a+k,f(k)) followed by z. Empty returns z; leaf prefixes one pair. Right half at base a+H produces accumulator then left half at a precedes it; every left key strictly smaller. walk = walkAcc at base0 and NIL. Each list cell tag walk.1((key,value,tail)).
- count=|dom f|; countFold adds one per exact walk cell, ending at NIL. SumFold adds each value exactly once. Count materializes walk and is not constant-time. A future implementation should cache checked subtree count if size hot. Proofs assume returning paths, no child-cut converted into success.
SOURCE · CALL.md stages ordered paid operands and includes callee entry in call; returns structural. LET.md and ANALYSIS.md select one continuation and propagate original cut. EDITION.md E3-a requires tree-shaped occurrence IDs and distinct earlier paid argument events. Generator expands every repeated AST occurrence into fresh written sites; scope check not installed admission.

## Exact candidate price formulas (component-wise)
INFERENCE under named descriptor and sufficient grants. Pair maxima independent (may have different witnesses). External argument evaluation excluded; body entry/call (1,0) included. Values width ≤b, all maximal at 2^b−1. Define Q(k,H), S(k,H), A(x,y) exact E3 compare/sub/add price pairs (not Q_z,S_z coarse budgets). H=2^(w−1), i=[k≥H], k'=k−iH. e=[k∈dom f], e≤n≤2^w−1+e.

Joint recurrence J(w,n,k,e,b,alpha,beta,δ) maximizes alpha·lookup+beta·set on same map constrained to n,e, where alpha,beta∈{0,1}, δ membership change under set (−e or 1−e, use 0 if beta=0).
At w=0 (n=e): L=(3,0) absent or (b+5,2) present; U=(4,0) if resulting absence else (b+6,2); J=alpha L+beta U.
At w>0 choose n_t in max(e,n−H)..min(H−1+e,n), sibling count n−n_t. New target count n_t+δ and sibling specify L',R' according to i. 
- P_L=(3,0) if n=0 (lookup stops); else (21+i,0)+Q(k,H)+iS(k,H).
- P_U=(16+i+2g,0)+Q(k,H)+iS(k,H), g=4 for a left/right call on empty,8 nonempty.
- join j=(4,0) both children empty, (13,5) left empty only, (12,5) otherwise.
- J=componentmax_{n_t}[alpha P_L+beta(P_U+j)+J(w−1,n_t,k',e,b,alpha*[n>0],beta,δ)].
The leaf maximum width b is attainable at all leaves; any allowed split count realized by distinct keys, target flag reserves or excludes one position. Costs on sibling depend only on emptiness for these routines. Inductively this is an exact joint recurrence, not addition of incompatible independent maxima.
Maximize over allowed k,e for fixed n,w,b to get exact worst component:
- lookup: J with alpha=1,beta=0,δ=0.
- remove: (5,0)+J with alpha=0,beta=1,δ=−e.
- insert/change failure: (5,0)+J lookup-only; success: (b+10,2)+J alpha=beta=1,δ=1−e. Insert succeeds iff e=0, change iff e=1.
- walk: (5,0)+V(w,n,0,b). V counts walkAcc, base offset a. n=0 V=(3,0); w=0,n=1 V=(13+bits(a)+b,6); else V=(32,0)+A(a,H)+componentmax_{j=max(0,n−H)..min(H,n)} [V(w−1,j,a,b)+V(w−1,n−j,a+H,b)]. Disjoint children attain each component maximum.
- count: (12,0)+V(w,n,0,b)+Σ_{s=0}^{n−1}[(10,0)+A(s,1)]. Count fold length fixed. Sum analogously adds (14,0)+A(acc,v) per cell, maximal row cost attained when v=2^b−1 (Add widths monotone).
formula.py computes recurrences; exhaustive width2 validation on all16 shapes, keys, b=8, six ops produced 138 conditional component maxima, all matched. Exact formulas are conditional prices for model, not installed contract claims.

Large n upper budgets (not exact): W lookup≤b+5+Σ_{z=1..w}(22+Q_z+S_z), set≤b+6+Σ(46+Q_z+S_z), change≤lookup+set+b+10. Let t=Σ max(1,z−1). C lookup≤2w+t+2, set≤7w+t+2, change≤9w+2t+6. Bounds allow every right descent with largest operands. Work O(w²+w log w+b) and C O(w²) rather than unit-cost O(w); retained tree nodes≤1+nw excluding descriptor/values. Walk scans ≤1+2nw calls and count pays walk construction + fold additions. No large actual allocations.

## 64-entry example and controls
START-64.json contains complete candidate root with one width6 input descriptor, W=10,000,000,C=1,000,000, catalogue constants, explicit site IDs, no interruption, a3b-pair label (descriptor/build bindings symbolic). Build k↦k for 0…63; change every eighth k (0,8,…56) to100; remove3,13; sum=2016+800−224−16=2576. Parent independently counted 62 remaining entries and sum2576. shape.py checks 17 defs/282 occurrences, depth7, 28 unique pool contents. AST model result2576, W89,987,C6,877; no installed output claim.

Frozen random panel (FREEZE.md, checks.log): seed266, 2000 sequences 301131 ops, max length300, widths1..6, values0..255. Every step checks complete walked map and specific result against dict. First six sequences separate explicit JSON site interpreter checks result and price against direct recurrence; they share arithmetic price helper, not installed independent execution. Ascending/descending/random 64-entry maps, all width2 subsets and permutations (65), remove/reinsert checked identical shape.

|operation|observed W/C component max|exact recurrence over envelope w≤6,b≤8|
|--|--:|--:|
|lookup|594/30|594/30|
|insert|1337/90|1340/90|
|change|1348/92|1351/92|
|remove|732/58|733/58|
|walk|5340/489|6477/705|
|count|6759/615|9884/1033|

No installed launch, native run, source edit, actual million-entry experiment, or malformed-input totality guarantee. Finite checks do not alone establish universal properties; induction and hypotheses do.

## Single language step
PROPOSED · Add a single canonical-map semantic dispatch with tag Lookup/Put/Drop/Size/Step, explicit finite key domain, equality by canonical sorted content, ordered iteration and option lookup. Meter logical updates independent of cache hit. Candidate tariff lookup W=1+w+b,C=2 if present else 0; update W=1+w+b,C=2+3w even on content hit; size W=1+bits(n),C=bits(n); step W=1+w+b plus output logical slots. These are illustrative prices, not adopted rows: need failed key/collision, descriptor validity, absence, cut ordering, exact quote and interning observations. First discriminating check: identical-content update twice vs omitted update with grants one below exact quote. Owner decision and paired semantics required.

## Reproduction
From scratch root under serial cap:
- flock queue-check.lock bash -c 'ulimit -v 1048576; python -B q0266/delivery/library.py'
- flock queue-check.lock bash -c 'ulimit -v 1048576; python -B q0266/delivery/formula.py; python -B q0266/delivery/panel.py'
- flock queue-check.lock bash -c 'ulimit -v 1048576; python -B q0266/delivery/shape.py'
formula.log and panel.log initial successful controls; checks.log final replay (random canonical test as frozen, widened comparison upper budgets). Initial candidate parse mistake corrected before any panel; first formula brute grouped walk/count by unrelated queried key, corrected grouping and reran. No candidate prices tuned. Final checks.log supersedes initial symbolic rows.
