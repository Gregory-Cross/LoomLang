# Dot 0278 · Counting finite graphs up to isomorphism

**PARTIAL — author evidence.** Three finite counts agree at n=0,…,6: 1,1,2,4,11,34,156. Theorems, three candidate E3 programs, three n=4 start documents, seven certificate refusal checks, and exact fully-funded logical prices at n≤5 are delivered. All 18 public input hashes match. A separate uncached interpreter validates the three serialized documents and agrees on all three prices. **NOT RUN:** actual descriptor binding, installed reader/admission, evaluator, native compilation, exact wire, implementation or physical resource qualification. The programs accept n plus explicit finite catalogues whose completeness and validity they themselves check, not bare n with an internal catalogue generator. n=6 canonical Python marks whole orbits rather than literally repeating all renamings for every label. n=6/7 E3 prices are conservative symbolic envelopes, not observed charges. No n≥7 graph search.

## 1. Sources and assumptions

SOURCE: INPUT_BINDINGS.json records 18 files acquired as public Git blobs at full stated commits, staged by parent intake and SHA-256 checked against the card before use. audit.py rehashes each staged file. Base 7bae139e15a710fc57c1136afbb8a795c8b267cc; prior 0265 proof report c4e08b7a18ccc9d20063e126e0cc2d0748b28e1d. No other repository source, linked page or capture opened.

SOURCE: E3/EDITION.md E3-a gives positive-arity resolved expressions and pool domain; E3-b gives exact event rows; E3-c specifies ordered call origins; E3-d B14 checks live primitive operands. E3-b explicitly says "Under full hold prepare Stage privately"; Commit publishes the debit/effect. PROGRAM-INPUT.md, program purchases and E3 sections, supplies fixed document members, input walk, one UTF-8 JSON with LF and EOF. Bound evaluator ADD, SUB, COMPARE, TUPLE, GET, LENGTH, CASE, ANALYSIS, MATCH, UNMATCHED, CALL, LET, RESULT, OUTCOME, OBSERVATION supply the semantic constraints, superseded on price by E3. The prior 0265 report §1–2 specifies assumptions A1–A6 and proof rules R1–R15.

INFERENCE: mathematical proof conditional on valid resolved start and typed immutable values, E3 reference rules and exact prices, actual distinct earlier origins at ready calls, independently adequate capacity and record delivery, no external interruption, classical finite arithmetic (0265 A1–A6). No implementation/wire refinement claimed. A failed, cut, interrupted or incomplete run yields no successful count. The printed descriptor digest is not a descriptor binding.

## 2. Mathematics

INFERENCE: vertices [n]={0,…,n−1}, unordered pairs i<j in lex order, m=n(n−1)/2, L=2^m. A graph is a length-m tuple of bits, lex order 0<1 (one empty tuple if m=0). The symmetric group S_n contains p=n! permutations. Each vertex permutation induces an edge-position bijection r_pi; the pullback image has g^pi_i=g[r_pi(i)]. This orientation gives exactly the isomorphism orbit because all inverse permutations are included.

An orbit is finite, nonempty, and totally ordered by these bit tuples, so it has exactly one minimum. Isomorphic graphs have identical orbits and identical minima; conversely if minima coincide, composing one renaming with the inverse of the other gives an isomorphism. Thus counting those labelled graphs g with g≤g^pi for all pi counts exactly one per class, no matter how many pi fix g.

Burnside double count: count pairs (g,pi) with g^pi=g. For a fixed pi, bits must be constant on each induced edge cycle; with c cycles there are exactly 2^c fixed graphs. For fixed g, s(g)=number of fixing permutations. Each fiber of the map pi↦g^pi has size s, because two permutations with the same image differ by a fixing permutation on the appropriate side. Thus |orbit(g)|s=p; summing s over one orbit gives p. Equate the two counts:

    q = (sum_pi 2^c(pi))/p.

This is integral, including n=0 and 1. Dividing the labelled graph count by p would be wrong since stabilizers vary. To count cycles without mutable state, for every edge i walk forward from r(i) until reaching i again (then return 1) or an index smaller than i (return 0). The walk follows a finite verified permutation cycle. Exactly one index per cycle contributes 1.

Third method independently traverses components of the graph whose vertices are labelled bit vectors and whose neighbor relation applies an adjacent vertex transposition. Those transpositions generate S_n: arbitrary orderings can be sorted by adjacent swaps. Thus each connected component is exactly an isomorphism orbit. This method does not use a minimum comparator or Burnside formula.

## 3. Complete checked input contract and proofs from text

PROPOSED: the explicit catalogue representation in these small proof demonstrations is:
* canonical unary input (n,P,R,A): n, tuple P of vertex permutations, corresponding edge permutations R, all labelled bit vectors A;
* burnside unary input (n,P,R), without labelled graph rows;
* certify unary input (n,P,R,A), A proposed canonical representatives only.

All programs validate the supplemental data; no producer is trusted. The accepted answer is a positive natural count; zero explicitly rejects an invalid catalogue/certificate (every n has at least one graph). Typed nested natural/tuple domain with bad lengths, ordering, duplicate and range is covered by ordinary tests. Arbitrary wrong-kind wire/control data NOT RUN. E3 wrong-kind length/get/compare yield none and outside-choice analysis yields structural none, not a successful number; no claim of exhaustive malformed-wire handling.

INFERENCE: all three use catOK. It recomputes p=fact(n) by multiplication via repeated Add, then requires lengths P and R both equal p. catRows verifies each p_i has length n, distinct entries <n (permOK, permValues, distinctBefore); lex strictly increases between consecutive rows. Exactly n! permutations exist, by choosing successively n,n−1,…,1 unused elements. Hence P contains all exactly once. prefix(n,x)=sum_{t=1}^x(n−t) counts all pairs before first endpoint x. index(n,x,y) for distinct endpoints is prefix(n,min(x,y))+max(x,y)−min(x,y)−1. routeWalk scans i<j and verifies the corresponding position equals index(n,p_i,p_j), routeOK also checks m positions. Thus R is precisely the full induced action. n=0 accesses no edge positions.

graphRows checks every row length m, each component below 2, and strictly increasing lex order. canonical requires exactly L such rows, forcing all labelled graphs present by cardinality. certify does not assume the list's cardinality. Input generation and transfer are not included in priced runtime; all validation is. The producer may use any method, including plain Python, without being trusted by the proof.

PROPOSED: PROGRAMS.txt has all 27 readable definitions and program.py generates resolved candidate site trees. No magic tuple builder, bitwise primitive, divmod, loop or n-ary unpriced operation. The three START-*.json files are complete proposed n4 framed documents for the distinct entries. Each argument occurs separately; the static audit walks every definition, every branch, parameter scope, positive arity and B14 operand restrictions. Compare arms cover all 0/1/2 order tags and no other choices are required. All pooled tuple inputs have unique content within catalogue.

INFERENCE: application of 0265 R1 (paid literal), R2 (paid local), R3 (let), R4 (paid call), R7/R8 (natural add/sub), R9 (Compare), R10 (selected analysis), R12/R13 (length/Get), R0 (top entry), R14 (well-founded recursive contract), R15 (tail-loop invariant where a self call is in whole-result position). Tuple and case formation and ruled matching are not reached; input tuples are already admitted immutable values. All ready call arguments are a paid local/literal/get/primitive/call, not analysis, each a distinct written occurrence. E3-c preserves nested-call producer at its caller-site Commit; same content does not merge positions. No call reuses another position's earlier paid assignment. No physical owner/receipt stream established, premise A4 remains conditional. Measures: tri/fact/powtwo/prefix decrease n or x; mul decreases b; quot decreases dividend by positive divisor; lex/distinctBefore/permValues/bitsOK/graphRows/catRows/countNormal/stabilizer/cover/fixedSum/cycles increase bounded index; routeWalk increases lex edge position or row; cycleMin follows verified finite orbit until i or smaller. These prove finite normal mathematical evaluation, not stack bounds.

* Canonical: stabilizer(g,R,m,i,p,z) maintains all examined images ≥g and z their equality count. routeCmp returns 0/1/2 for original versus pullback lex comparison. Smaller original preserves z, equal adds one, larger immediately returns 0. At i=p, canonical graphs return positive s (identity fixes), others return zero. countNormal accumulates positive stabilizers across the validated complete A. Thus exactly one label per orbit contributes, as §2.

* Burnside: cycles sums cycle minimum flags across m positions, so c(pi) exactly. fixedSum iterates all p rows and adds powtwo(c); powtwo(0)=1, each next doubles by Add. quot uses invariant original dividend=q0*b+a and repeatedly subtracts positive divisor b, producing q0 when a=0; nonzero remainder returns 0. Division exact by double-count proof. Thus both programs return q, without either trusting another's answer.

* Certificate: the stranger receives CERTIFICATE.json (n,P,R,A; display integers may be discarded). certify checks P,R, sorted binary distinct A; cover checks each minimal by positive s and adds the verified orbit size p/s. Every two distinct canonical vectors have disjoint orbits, so on each prefix the sum counts exactly their disjoint union. On final row require sum exactly L, return |A|. Hence every orbit is covered, none counted twice. The checker only verifies proposed representative images and orbit-size sum; it does not run the labelled-census search again. This is not a claim of succinctness for large n. Omitting a representative reduces size; duplicates/unsorted fail order; noncanonical fails minimality; malformed/omitted action fails validation. Seven controls pass. An actual implementation proof is separate.

## 4. Exact tariff model

SOURCE E3-b: for naturals x,y, widths a=bits(x), b=bits(y), d=max(a,b), h=bits(2(a+b+2)), bits(0)=1. Add=(a+b+3(d+1)+4h,bits(x+y)); Sub=(a+b+a+2(d+1)+4h,bits(max(x−y,0))); Compare=(a+b+4+4h+2d if equal widths, else a+b+4+4h; construction 2). Get inside=(2+bits(i),0); Length=(1+bits(j),bits(j)), entry/local/literal/call=(1,0). Let/analysis/transfer structural. Source quotes and event order apply even to identical/interned values; no second body entry. 

INFERENCE: the exact recurrence is program.py evaluate/invoke: evaluate ordered child expressions once, sum their triples (W,C,paid), append one row triple, then add only selected arm or called body. Top entry adds (1,0,1). Cache stores pure body *whole triples*, charged anew on each invocation, so does not remove any logical payment. audit.py independently walks and interprets serialized site documents without cache or importing program.py, computing the rows separately. n4 agrees on all metrics.

| n | q | canonical W/C/paid | Burnside W/C/paid | certificate W/C/paid |
|---:|---:|---|---|---|
| 0 | 1 | 1,127/78/234 | 817/56/173 | 1,267/87/259 |
| 1 | 1 | 1,643/108/311 | 1,333/86/250 | 1,783/117/336 |
| 2 | 2 | 5,349/345/953 | 4,200/269/719 | 5,646/365/1,002 |
| 3 | 4 | 34,866/2,234/6,042 | 21,087/1,359/3,414 | 29,469/1,892/5,008 |
| 4 | 11 | 406,938/26,284/67,457 | 145,639/9,644/22,046 | 252,731/16,364/40,766 |
| 5 | 34 | 8,120,544/532,435/1,294,843 | 1,193,472/80,803/170,226 | 2,916,769/193,506/447,289 |

n4 certificate uses W252731 versus canonical406938; n5 same ordering (2,916,769 versus 8,120,544). Burnside is cheaper for just counting (W1,193,472 n5), but does not validate the offered representative list. No physical performance claim.

### Estimate for n=6 and 7 (symbolic conservative envelopes)

INFERENCE: vertex cycle type a=(a_i) a partition of n has p/(product_j j^{multiplicity(j)}·multiplicity(j)!) permutations, since cycle rotations and equal-length cycle permutations are repeats. Within a vertex cycle length j, edge orbits are classified by cyclic distance 1..floor(j/2). Across distinct cycles lengths x,y each pair orbit has length lcm(x,y), so xy/lcm=gcd(x,y) orbits. Hence induced edge cycles are sum_i floor(a_i/2)+sum_{i<j}gcd(a_i,a_j). Evaluating 11 and 15 integer partition types gives q6=156 and q7=1044; ESTIMATES.json binds each finite case. No n7 graphs constructed.

Let L=2^m, p=n!, q=count. Conservative body-invocation bound V=20+(n+2)^2+5(m+2)+p[20+4(n+2)^2+4(m+n+2)(n+2)] covers catalogue validation and fixed startup helpers: triangle, factorial/powers, per permutation n scans of ≤n previous entries, prior lex scan, ≤m+n+1 route-walk iterations each taking an index and prefix recursion ≤n+1. Padding exceeds wrappers. G(k)=2+k(2m+10) covers graphRows (bit and lex scans each ≤m+1); S(k)=2+k((p+1)(m+3)+5) covers per-row stabilizer (p route comparisons of ≤m+1). Total body bounds canonical V+G(L)+S(L); Burnside V+p[m(m+1)+3m+8]+q+11 (m cycle walks ≤m+1 each, outer cycle/power helpers ≤m+1 each, q+1 quotient steps); certify V+G(q)+S(q)+q(p+2)+10 (each orbit quotient ≤p+1 steps plus cover overhead). No observed n6/7 E3 price.

Each emitted body has at most 543 written sites across the document set, so E=1+543×body bound covers paid events, including top entry. All reached naturals for n6/7 are ≤M=pL (factorial, counters, graph counts, sum of p powers, and orbit coverage ≤L), including catalogue lengths and index arithmetic. B=bits(M); single event W≤5B+4+4bits(4B+4), C≤max(B,2) by row inequalities. Multiply by E. These are intentionally loose upper envelopes.

| n | arm | paid upper | W upper | C upper |
|---:|---|---:|---:|---:|
| 6 | canonical | 232,114,297,012 | 36,441,944,630,884 | 5,802,857,425,300 |
| 6 | burnside | 510,385,249 | 80,130,484,093 | 12,759,631,225 |
| 6 | certify | 1,560,062,350 | 244,929,788,950 | 39,001,558,750 |
| 7 | canonical | 137,839,763,959,717 | 28,394,991,375,701,702 | 4,686,551,974,630,378 |
| 7 | burnside | 5,356,451,194 | 1,103,428,945,964 | 182,119,340,596 |
| 7 | certify | 75,372,658,207 | 15,526,767,590,642 | 2,562,670,379,038 |

These are logical estimates, not executable deployment promises. At n6 canonical A alone has ≥32768·16 catalogue path visits, beyond the stated PI admission-walk bound 100,000; n7 full route catalogue also very large. Real admission, stack and record costs require separate qualification. No large E3 execution.

## 5. Runs, certificate controls, checking

INFERENCE: plain Python canonical method scans labels increasing by numeric value of fixed big-endian bit vector. On first unassigned x, computes all p images, checks x is their minimum and no overlap with assigned graphs, then marks complete orbit. Thus counts same normal forms without literally repeating each orbit's action for every member, including n6. Plain Burnside uses visited edge cycles, not cycle-minimum flags. Third uses independently produced adjacent edge maps and components, not the full route catalogue. Three counts agree:

| n | labels | p | normal/Burnside/third | orbit images | adjacent swap incidences |
|---:|---:|---:|---|---:|---:|
| 0 | 1 | 1 | 1/{'value': 1, 'W': 817, 'C': 56, 'paid': 173, 'cache_misses': 16}/1 | 1 | 0 |
| 1 | 1 | 1 | 1/{'value': 1, 'W': 1333, 'C': 86, 'paid': 250, 'cache_misses': 23}/1 | 1 | 0 |
| 2 | 2 | 2 | 2/{'value': 2, 'W': 4200, 'C': 269, 'paid': 719, 'cache_misses': 54}/2 | 4 | 2 |
| 3 | 8 | 6 | 4/{'value': 4, 'W': 21087, 'C': 1359, 'paid': 3414, 'cache_misses': 220}/4 | 24 | 16 |
| 4 | 64 | 24 | 11/{'value': 11, 'W': 145639, 'C': 9644, 'paid': 22046, 'cache_misses': 1240}/11 | 264 | 192 |
| 5 | 1024 | 120 | 34/{'value': 34, 'W': 1193472, 'C': 80803, 'paid': 170226, 'cache_misses': 9013}/34 | 4080 | 4096 |
| 6 | 32768 | 720 | 156/156/156 | 112320 | 163840 |

Independent n4 audit: burnside 19 definitions/1202 sites; canonical 20/1608; certify 21/1663. Scope/tree/arity/B14 and content uniqueness pass; prices and return 11 agree with both models. These are normalized semantic results only, not a decoded actual wire. No installed descriptor bytes among inputs; K0/H0 context labels do not authenticate an installed build. No private owner/ticket or record ordering qualification.

All five named frozen refusal groups (omission, duplicate, noncanonical, nonbinary, bad route) returned 0, and two separately reported supplemental controls (missing permutation, unsorted list) likewise. CONTROLS.json holds their model prices. No cap reached. Largest bounded census action images 112320, adjacent incidence count 163840, model cache misses 73159, well inside frozen ceilings. Actual malformed JSON/document controls NOT RUN. 18 successful tariff runs, 7 refusal runs, 3 independent document replays, 7 three-way plain counts. Reviewer should bind actual descriptor, run three starts on evaluator, independently check proof and false certificates.

## 6. Reproduction

FREEZE.md precedes checks, RUN.log has actual counts/model results/Python version. AUDIT.log independently rechecks the emitted documents and 18 public digests. ESTIMATE.log is separate integer formula arithmetic. COMMANDS.md records serialized 1 GiB runs. INPUT_BINDINGS.json lists only public sources; OUTPUT_BINDINGS.json is last. No actual compiler, external solver, private paths or owner records used. Candidate semantic evidence only.
