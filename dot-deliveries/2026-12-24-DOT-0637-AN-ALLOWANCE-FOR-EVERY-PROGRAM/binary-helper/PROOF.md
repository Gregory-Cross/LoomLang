# 13 binary code distance, plain rectangular evidence — paper upper bound

**Author-assist; paper proof of a restricted source/row bound, not a Lean theorem.** SOURCE: base examples/13-code-distance/program.json (SHA256 239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6), examples/run.py (9957e20845b8999de95f43db3a4253e60fcd5790a583cd86791898f0a90ae64c), E3/LoomE3/Price.lean (9164176bb2a1a652e9a1a8e917823f768918bcb950d87f09075f783e1296b21a), Value.lean (d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad). Each checked before substantive use. The edition must use those common natural rows. No new E4 bit operations occur in this route.

## Domain and visible sizes

INFERENCE: the exact plain input tuple is (n,G,d,0,(coef,word),W), where n,d are naturals; G has m rows, each n bits; coef contains m bits, word n bits, W exactly 2^m words each of n bits, all entries natural 0 or 1. This includes false evidence of these shapes. It proves only ordinary unmarked logical price and not reference admission limits, depth, or host resources. Outside this shape or in other claim modes, this bound says "no proved number". The UI adapter specifically permits plain claims and d>0; the paper count covers d=0 early refusal too. The domain guard should use integer (not bool) for the claim in any non-Loom host representation; the bound.py guard is on Loom-style abstract tuples.

PROPOSED formula: B=bits(max(6,n,m,2^m,d)), p=bits(4B+4), P=2^m-1. Let (L,Q,A,J,H,F) be the six counts in bound.py counts(n,m), simple closed finite sums over 17 rows (not execution counts). Then

    W = 1 + L + (4B+4+4p)Q + (5B+3+4p)A + (B+2)J + (B+1)H + 3F
    C = 2Q + B(A+H) + 2F.

The following two inductions give the inequality.

## 1. Value/size induction

- check reads six in-bounds fields and computes m as length(G). Only literal naturals 0 through 6, n, m, d, counters, bit values, weights and lower-list lengths occur. Its plain mode is ordinal 0: at s89 true selects plain via s98, not strong at s92; at s80 the 'one' comparison is false and at s60 the 'three' comparison is false. The source never enters strong, zeroRows or another mode.
- Matrix, vector, weight, colParity, wordScan, plainWord loops start at 0 and increment their index by one only on the i<bound branch. Matrix calls vec on in-range G[i]. vecScan reads indices < its checked length; colParity reads selected coefficients at j<m and G[j][i] with j<m,i<n. The weight is sum of examined bits, hence at most n. XOR of two bits via the source xor function remains a bit.
- wordProof checks pair length 2 and independently checks both vector lengths and bit ranges; then wordScan reads the admitted word and computed parity. At mismatch it returns false immediately, never increasing the weight further.
- pow2(m,0,1) has p=2^i at activation index i, proved by its doubling recursion, including final p=2^m.
- plain checks the lower-list length against p; W[0] exists since 2^m>=1. Its weight-zero check scans only that word, then blocks starts j=0,p=1. At each block j<m, p=2^j, pairLoop increments k from 0 to p, and selected lower indices k,p+k satisfy 0<=k<p and p+k<2p<=2^m. At j=m the final comparison uses p=2^m. plainPair checks lower word length and plainWord weighs its checked XOR relation; a mismatch returns false, no later recursion in that pair.
- Therefore each obtained natural and each newly formed natural in this route is <= max(6,n,m,2^m,d); get indices have width <=B, and every get reached on the typed route is in bounds. If a wrong evidence causes a truth case to be fed onward as a number, the source's wrong-kind compare uses h(x)+h(y)+1<=2B+1, smaller than the bound on correct compare, and produces none (no truth branch), without additional loop iterations. No constructed tuple occurs; the only explicitly formed case has empty tuple content and costs (3,2). All compared or added natural operands have width <=B. The common natural compare is <=4B+4+4p / 2 and natural add <=5B+3+4p / B; the latter C<=B uses the result invariant, not a generic result-width bound B+1. Length costs <=B+1 / B and get <=B+2 / 0. A local/literal/ordinary call costs 1/0. Structural let/case_of have no independent charge. Entry costs (1,0).

## 2. Activation induction and static site accounting

One recursive call, decreasing the remaining indexed length, is possible per loop activation in each listed function. Every early refusal only truncates this bound; no indirect recursion on the plain route except those self-loops. Let V=mn+m+2n.

| Function | At most this many activations | Why |
|---|---:|---|
| check, matrix, wordProof, plain | 1 each | syntactic call sites, plain route only |
| matrixScan | m+1 | m row steps plus terminal |
| vec | m+3 | m matrix rows, coefficient vector, witness word, W[0] |
| vecScan | V+m+3 | V total nonterminal positions, one terminal per vec |
| wordScan | n+1 | one witness word |
| colParity | n(m+1) | <=n calls scanning m coefficients each |
| pow2 | m+1 | m doublings plus terminal |
| weight | n+1 | only W[0], excludes unreachable zeroRows route |
| blocks | m+1 | m blocks plus terminal |
| pairLoop | P+m | block j contributes <=2^j+1 ; sum of geometric lengths P plus m terminals |
| plainPair | P | <=one per nonterminal pairLoop iteration |
| plainWord | P(n+1) | <=one scan per pair |
| xor | nm+Pn | <=one per coefficient, <=one per plainWord position |
| eq | 9+1+(m+3)+1+n+nm+Pn+(nm+Pn)+2P+1+2 | include all nine check occurrences, one matrix, vecs, one wordProof, wordScan positions, colParity positions, plainWord positions, each xor, two per plainPair, one terminal blocks, two in plain |
| le | 4+V+2P | four check occurrences, each vecScan position and two per plainPair |
| lt | 3 | all three check occurrences |

The recursion induction is on remaining loop length; for cross-calls, the rank is the acyclic helper call hierarchy after removing self edges (check/ordinary helper may call lower ranked helper only). Summing indexed loops handles repeated activations without double counting: a paid ordinary-call site belongs to the caller and callee body is counted once via activation count. No separate callee entry quote.

Per activation we may pessimistically charge *all* source paid sites in that definition, including mutually exclusive branches. Number of occurrences (not unique nodes) is the row in bound.py C. audit-sites.py independently traverses the actual root-to-child graph through all branches, checks every site occurs exactly once in that tree and matches the hand counts, with SITE-AUDIT.log. This means the per-activation sum covers every execution path without assuming a chosen branch. check includes even unreachable branch sites in its per-activation cost, but we never count the unreachable branch callees (the mode guard excludes them). Multiplying per-activation site counts by the activation bound and summing over definitions proves the total event-category inequalities and hence the formula above.

**NOT RUN**: universal Lean kernel proof of this bound, native evaluator execution, all other modes, malformed input, installed compiler or production qualification. The price model is direct Python over this finite bound graph, checked only on 7 friendly size cases and not a substitute for the paper induction or independent review. The first model result equals the bound README's historical 4115/256.

## Measurements and weakened controls

The first five measured friendly sizes, after coefficient freeze, have W ratios 1.72–1.96 and C ratios 1.54–1.91. Supplementary sizes through (7,7) remain below 2.24 on W, 2.15 on C. See MEASURE.json and MEASURE.log (model, not native). For m=5,n=5 the replacement P=m gives (34436,2124) vs (46846,2908); both axes fail. The replacement B=1 for m=2,n=3 gives C=412 vs 413, so insufficient even though W remains sufficient. Both changes break the local induction premise (sum of block lengths or width bound). R0 claim ordinal 1 corrected to 0 before measurements; original preserved; coefficients unchanged.

Suggested command integration: if right(x) holds return formula(x), otherwise retain no proved number unless another separately proved row applies. Page sentence: "For a rectangular binary plain certificate with m generator rows, n columns and all 2^m lower words explicitly present, the allowance is the static six-count formula, scaling with (2^m-1)n and the widest visible counter." No general solver search; generator matrices in measurements are trivial identity or one all-ones row.

For a hand-calculable presentation, expanding counts(n,m) into six polynomials gives:

    L = 444 + 102n + 120m + 55nm + 90P + 38nP
    Q = 32 + 8n + 8m + 5nm + 6P + 3nP
    A = 12 + 7n + 9m + 2nm + 4P + 2nP
    J = 17 + 7n + 6m + 4nm + 5P + 3nP
    H = 12 + 2m + P
    F = 3

These follow by distributing the table multiplication; coefficient expansion was also checked against the table on a 6×6×5 grid of independent n,m,P values (180 checks), not used to infer the original conjecture. Presentation only; frozen formula unchanged.

The Python model run completed in under a second; no heavy run or shared build slot was needed. The run command used timeout 180s, but no kernel/native process. No physical resource constraints were approached.
