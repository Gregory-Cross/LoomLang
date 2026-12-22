# 0227 · exact finite questions, two ways each

**PARTIAL — six finite mathematical enumeration questions worked, 21/21 two-method tables and 6/6 small hand controls agree.** The complete tables and standalone Python model are delivered. The 60-candidate gate and six selections were sealed by hashes before any census. Two complete paper E3 programs cover the first two small controls; no compiler or native run. The missing part is literature verification: this card permits twelve project documents only, none being a mathematical bibliography for these six questions. I cannot establish published table endpoints or absence of a faster formula, and do not call any of these counts new. The next cases were unseen *by me*, not necessarily by mathematics.

## 1. Gate and selection

SOURCE · `docs/design/FRONT-PAGE.md`, introductory purpose and gauge discussion: cheaper representations answer a client’s questions while retaining the requisite information; SkeinLab seeks mathematical connections. SOURCE · `docs/design/DESIGN.md`, §0.2 separates standing and §0.4 distinguishes built work. This motivates the following finite experiments but does not make a numerical result a checked Loom theorem. SOURCE · `compiler/m2/editions/E3/EDITION.md`, E3-a/d and B14, governs the small paper programs, not these Python runs.

The frozen gate is FREEZE.md. CANDIDATES.md lists 60 concrete questions (54 struck, 6 kept) and why each strike happened. SELECTION.md chooses cases, carriers, explicit candidate bounds, personally known methods and manual control predictions in advance. Gate applies to the **joint questions**, not easier marginals, which often have formulas. No known quicker joint formula/recurrence is claimed here beyond **MEMORY UNVERIFIED**. The two searches use materially different structural generation and tests, but share object definitions and basic arithmetic; there is no independence from an incorrect mathematical specification.

The following are *not* proposals for general-purpose search speedups. The small limits are deliberate. A published closed formula, faster recurrence or previously tabulated joint table would disqualify a candidate under this gate. The confirmatory research step before increasing size is to ask a mathematician to check exactly that question, using bibliographic sources in a separate authorized card.

## 2. Summary, actual results

SOURCE (executed this card) · CENSUS.log, TABLES.json, RESOURCE.log. Each full key→count map is in TABLES.json. All counts are integers, shape counts are translation-fixed, not modulo rotations/reflections, and every other object count is labeled.

| ID | Cases in order | Kept objects in order | Table strata in order | Generated candidates (last case, A/B) |
|---|---|---|---|---|
| T | 4,5,6 vertices | 16,125,1296 | 2,3,6 | 3003 / 1296 |
| Y | 3,4,5,6 squares | 6,19,63,216 | 1,3,4,6 | 2412 / 993 (growth also counts partial expansions) |
| S | 4,5,6,7 positions | 15,52,203,877 | 6,10,22,37 | 877 / 877 |
| A | (q,k)=(2,3),(3,5),(5,5) | 4,126,53130 | 1,2,9 | 53130 / 53130 |
| P | n=3,5,6,7 | 4,28,116,576 | 3,7,11,15 | 5040 / 5040 |
| M | n=2,3,4 | 0,1,16 | 0,1,2 | 4096 / 4096 |

Serial 1 GiB virtual memory cap, 2,000,000 maximum complete candidates per method/size; measured maximum was 53,130. Total shell elapsed ~1.388 s (timings are provenance only, not an algorithm performance claim). No timeouts or fatal model failures after the shell-timing command was corrected; INITIAL_COMMAND.log records the absent host timing executable. No test was weakened.

## 3. Six worked questions

All six have the same **literature status UNSURE**: known table endpoint unavailable and shortcut exclusion personal recollection only. The result tables and algorithms are author evidence. No assertions about published priority.

### T · trees: degree information versus distances

**Definition.** For every undirected labeled tree on [n], count by key (number of degree-one vertices, maximum graph distance, sum of distances over all unordered vertex pairs). This is not the known total tree count, nor the separate leaf count. The table at n=6 is:

| key | count |
|---|---:|
| (2,5,35) | 360 |
| (3,4,31) | 360 |
| (3,4,32) | 360 |
| (4,3,28) | 120 |
| (4,3,29) | 90 |
| (5,2,25) | 6 |

**INFERENCE / derivation.** A: pick every (n−1)-element subset of unordered pairs, perform breadth-first search from every root; reachability + n−1 edges implies tree, and first visit distances are shortest. B: pick every length n−2 word; decode by repeatedly attaching smallest currently degree-one unused label to next word entry, subtracting remaining degrees; finally join last two. Reversing via deleting smallest leaf recovers the unique word. Floyd distance closure instead of root traversals computes all pair distances, and leaf count comes from occurrence multiplicities. Thus independent generator/completeness arguments and independent distance calculations. The shared assumption is that the pair sum is over unordered pairs once.

**Control:** n=4 stars give 4 and paths 12, as in the paper proof. **Next cases:** n5 and n6, measured above. Next prospective n7: C(21,6)=54264 edge selections vs 7^5=16807 words, within the frozen candidate ceiling but **NOT RUN**. Largest state O(n²); direct root/Floyd O(n³) upper per candidate.

**Certificate:** individual tree and labeled distances are cheaply verified by BFS. Example star on 0 with spokes to 1,2,3 has key (3,2,9), path 0–1–2–3 gives (2,3,10). Completeness of each stratum still requires a coverage certificate (one checked word per tree or exhaustive edge masks); Cayley count checks total but not correct allocation. TABLES.json is not itself that full witness list.

**Why care:** graph theorists and representation researchers can use a fixed exact panel to ask what is lost by recording only diameter/leaves rather than distance sum. n6 already supplies equal (leaves,diameter) with differing distance sum. No claim this collision is novel.

### Y · fixed polyominoes: perimeter versus articulation

**Definition.** Connected subsets of n unit squares on the integer lattice under edge adjacency, quotient by translations only. Count by (number of exposed unit edges, number of squares whose deletion disconnects remaining adjacency graph).

At n=6 the six keys are (10,0):2; (12,1):4; (12,2):36; (14,2):8; (14,3):84; (14,4):82.

**INFERENCE / derivation.** A: enumerate all n-cell subsets within their exact bounding rectangles w×h. Any spanning tree of a connected cell adjacency graph uses n−1 unit edges, of which at least w−1 are horizontal and h−1 vertical, so w+h≤n+1. Restrict to true extrema and connectivity, count exposed sides and cuts by deletion reachability. B: grow from one square by every adjacent empty cell and translate minima to zero, storing each normalized shape once. Every connected shape admits a spanning tree with a removable leaf, so all shapes grow this way. Compute perimeter using 4n−2×adjacency pair count; delete each cell and merge components along remaining adjacent pairs. Enumeration differs profoundly from selecting rectangular occupancy, and articulation uses component merges rather than graph traversal.

**Control:** all six fixed triominoes have (8,1). **Next:** n4,5,6, measured. Prospective n7 has true rectangle width+height≤8, maximal area16; sum of at most 28 choices C(16,7) < 321,000 rectangular subsets (loose). Connected growth from previous 216 fixed shapes scans at most 216×24 neighbor contacts. **NOT RUN**. Largest state is stored shape set; current n6 only 216 shapes plus previous level.

**Certificate:** shape coordinate list, adjacency edge list, and deletion-component partitions; each stratum membership can be checked directly. For completeness provide normalized shape lists and checked one-square extension frontier at each size, or exhaust all anchored rectangles. Distinctness and coverage still require work proportional to list or exhaustive frontier. Example 2×2 square (8,0); line of length 3 (8,1).

**Why care:** discrete geometry and lattice modelers may want both boundary and failure-under-cell-removal statistics rather than area or perimeter alone. At n6 perimeter 14 alone does not determine articulation count.

### S · set partitions: size profile versus arc crossings

**Definition.** Partition the ordered labeled set [n]. In each block a1<...<ak draw arcs (ai,ai+1). Count by nondecreasing block sizes and number of unordered crossing arc pairs (a<c<b<d or c<a<d<b). The final element of each TABLES.json key is crossing count; all preceding elements are block sizes.

**INFERENCE / derivation.** A: choose block containing least remaining position (each subset of others once), then partition remainder recursively. Count crossing arc pairs directly. B: generate restricted-growth strings starting at zero, each position either an earlier label or next fresh label; labels correspond uniquely to blocks ordered by first appearance. Scan the string; when closing new arc (a,b), count previously closed arcs (c,d) with c<a<d; since d<b, exactly crossings are counted, once at the later closure. Independent block-first versus position-first combinatorial encodings; crossing tests use unordered arc comparison versus close events.

**Control n4:** 15 partitions and exactly one crossing, {{0,2},{1,3}}; keys (2,2,0):2 and (2,2,1):1 distinguish partitions not distinguished by block-size summary. **Next:** n5,6,7, measured. At n7 key (2,2,3,5) has count 1, no other >5 crossings in that group. Prospective n8: elementary upper 8^8 exceeds gate, but actual B8 from Stirling recurrence is 4140 (MEMORY UNVERIFIED; can recompute by partition recursion before authorizing). **NOT RUN**. O(n²) crossing checks per partition, small recursion depth n.

**Certificate:** canonical blocks and explicit crossing pairs; exact block-size and crossing counts check cheaply. Completeness would require a verified restricted-growth census or partition-recurrence with all crossing contributions, not only Bell total. This is not a general recurrence discovery.

**Why care:** ordinary partition combinatorics; the joint census separates summaries that erase ordering. The table may be a useful ground truth for potential crossing-profile identities (no conjecture asserted).

### A · point sets: line counts and directions

**Definition.** In F_q² for q prime 2,3,5, pick unordered k distinct points. Count by (collinear unordered triples, number of distinct direction classes of pairs). Direction is a nonzero difference vector modulo nonzero scalar, i.e. two differences have zero determinant. This is not a count up to affine transformations.

**INFERENCE / derivation.** A: choose k distinct plane cells, enumerate point triples via their cross-product determinant and pair differences via determinants. B: enumerate each row's occupied y positions under remaining cardinality; build vertical lines x=b and all other lines y=mx+b explicitly. Each triple is collinear iff it lies on one line, uniquely since any distinct pair determines one line; add C(h,3) for line occupancy h. Direction appears iff some line in that parallel family has ≥2 points. The tests use point-level equality versus explicit geometric incidence, not the same loop. Both generation systems rely on the same finite coordinate domain. They are related encodings, not two independent mathematical definitions of the field.

**Control (q,k)=(2,3)** all four triples have (0,3). **Next q3 and q5 with k5:** measured. q5 yields nine strata, the 30 point sets in key (10,1) are exactly the full lines (six directions × five lines); the (1,6) stratum has 24,000 sets. Additional known-hand check not needed for the original freeze. Prospective q7,k5: C(49,5)=1,906,884, close to cap; test feasibility separately, **NOT RUN**. Size O(q³) for explicit incidence data; measured calls tiny at q5.

**Certificate:** list of points, lines with ≥2 points and triple counts, verifying all q(q+1) lines; membership and count of hits directly checkable. Completeness still requires all subsets or a proven orbit/count decomposition with stabilizers; none supplied here. The independent total C(q²,k) checks only coverage total.

**Why care:** finite geometry; a direction profile can distinguish arrangements with the same collinear triple count, and the table may support questions about loss of local incidence information.

### P · permutation cycles, inversions and major index

**Definition.** For permutation word p[0..n−1] of [n], inv=number of i<j with p[i]>p[j]; maj=sum (i+1) where p[i]>p[i+1]. Retain only inv=maj and count by cycle-length partition of mapping i↦p[i].

**INFERENCE / derivation.** A: enumerate all words, compare all position pairs, calculate descents, then traverse permutation cycles. B: choose cycle containing least unused label, choose its remaining members and order them after that least label; recurse on residual labels. Unique rotation anchor and order of first labels permits exactly one representation of every permutation. Derive word by successor relation; sum prior-greater contributions as each value arrives and accumulate descent locations. Common comparison predicate by necessity, not two completely independent statistics; word versus cycle generation is the main independence. The major-index test shares the same adjacency definition, a residual shared fault risk.

**Control n3:** 012,102,120,210 pass; one identity, two transpositions and one 3-cycle. **Next n5,6,7:** measured 28,116,576 retained. n7 has 77 of cycle type (7,) and 102 of (1,6). n8 prospective 40320 words/cycle objects, **NOT RUN**; O(n²) direct comparisons and depth ≤n.

**Certificate:** explicit permutation, cycles, inversion-pair and descent-position lists. Completeness must include all words or cycle decompositions, since the known factorial count does not identify which pass. No claim that equal-statistic permutations have previously unknown enumeration.

**Why care:** permutation-statistics researchers; cycle type adds a condition not present in the classic marginal Mahonian count. Gate should be reviewed by a domain expert because joint-statistic literature is substantial.

### M · tiny commutative idempotent nonassociative distributive tables

**Definition.** On [n], operation * has x*x=x and x*y=y*x. Require for all x,y,z, x*(y*z)=(x*y)*(x*z); exclude any associative table. Count by nondecreasing multiset of cardinalities of images of left translations Lx:z↦x*z. This is a tiny labeled table census, not an algorithm for algebraic systems.

**INFERENCE / derivation.** A: select all off-diagonal unordered-pair outputs, fill symmetric table and diagonal; check every distributivity and associativity triple. B: partition unordered pairs into n ordered, possibly empty output fibers (recurse by choosing a fiber, remaining pairs then final fiber). Build maps from pair memberships. Each map must preserve every pair and its output; diagonal preservation is automatic by idempotence. Associativity holds iff Lx∘Ly = L_(x*y) as maps for all ordered x,y. Reject when this holds. Thus table-level equalities versus map compositions; shared identity definitions but different carriers for the proof. This property and rank-like image sizes are not cryptographic or solver targets.

**Control n2:** both choices associative, zero retained. **Next n3,4:** measured 1,16; at n4 multiset (1,4,4,4):4 and (3,3,3,4):12. Prospective n5 has 5^10=9,765,625 > cap, so **STOP at n4** under this gate; no extrapolation. Work O(n³) table equality tests, state O(n²).

**Certificate:** table, checking identities and violating associativity triple, plus explicit image sets. Example n3 off-diagonal products 0*1=2,0*2=1,1*2=0 with x*x=x; distributivity check finite, (0*0)*1=2 but 0*(0*1)=1. Count completeness requires full pair assignments or full fiber partition census. No cheaper global counting certificate claimed.

**Why care:** ordinary finite algebra researchers may want small examples distinguishing distributivity from associativity while left translations reveal coarse structure. This is the weakest keeper pending literature because algebra classification results may supply a shortcut.

## 4. What is proved, what is only reproducible

The hand arguments establish correctness/completeness of each finite generator under its stated domain and each property test's mathematical interpretation. Python desk runs reproduce the exact finite tables. They are not checked Loom executions. A count alone is not a short independently verifiable lower *and* upper certificate: a witness alone shows only existence, a list of distinct valid objects only gives a lower bound. Providing all classified objects plus generator coverage proof and independent replay is an honest certificate strategy; on these tiny cases replay is already cheap. Merely checking table totals (or the existence of a witness for each key) does not prove the counts. Code is readable and standalone rather than a trusted solver.

The pairwise comparisons in each family cover the *same* specification. Independence here is practical, bounded, and not absolute. A and M are particularly vulnerable to shared domain convention; P has shared descent-condition syntax; T and Y have the strongest different carriers and control proofs. No assertion that a common bad assumption is ruled out. The manually derived controls are the third check at one size per family.

## 5. Lean for work next

PROPOSED · **T first**, because it provides actual separating examples, the two finite generators have clean inverses/completeness, and n7 remains cheap. **Y second**, because the two geometric descriptions and two articulation tests are strong contrasts; n7 within cap. S third; A fourth (q7 close to cap); P fifth (literature-check risk); M last (next natural size exceeds current budget). The next step is *not bigger blind batch computation*: verify each exact joint question against mathematical literature, refine the gate, then commission the winning small case's actual E3 entry and independent checker. See PAPER_PROGRAMS.md for the exact two paper entries and admission caveats.

Overall, this is a usable six-question finite research queue, not six discoveries. All six yielded nontrivial joint tables in bounded experiments. The evidence is good for choosing first small language exercises, but the user's more ambitious aim — a mathematically worthwhile count genuinely not known by cheaper methods — remains unverified.

## 6. Separately frozen follow-up

SOURCE (executed this card) · FOLLOWUP-FREEZE.md, FOLLOWUP.json: report review noticed n4 was omitted between P's hand control n3 and first selected unseen n5. Before running n4, separately froze this fill-in and literal paper-arithmetic checks. Both original P methods visited exactly 24 permutations and agreed on 10 retained in five strata: (1,1,1,1):1; (1,1,2):2; (1,3):4; (2,2):1; (4,):2. This makes **22 matched tables** including the follow-up. Original 21-table freeze and results remain unchanged. Standalone arithmetic models of both printed paper programs returned (12,4) and (8,1,6); these still are not E3 runs or evidence of admission, fuel or installed execution.
