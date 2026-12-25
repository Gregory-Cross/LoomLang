# Independent page-use trial — a known mathematical idea

**PASS WITH NITS. STOP/KNOWN was clear and useful.** I read only the frozen PAGE.md (SHA-256 a146535e887cdca7bb445774a4ac5bc3533750016b00c1b288933c74ac2ff588), no other card files or author code. I used the page prospectively on a small graph-counting question, with a live lookup of the nearest result and hand checks. No program written or executed. This is a compressed reader trial, not a full Monday workday or a fresh independent mathematical review.

## A — Exact question, small instance

Let G be a finite simple undirected graph with a fixed labelled vertex set V and edge set E. An orientation chooses one direction for each edge; two orientations are equal iff every edge is directed identically. We do NOT quotient these orientations by graph automorphisms or by relabelling. Let a(G) be their count subject to there being no directed cycle. Let P_G(q) be the polynomial counting proper labelled q-colourings for positive integer q. My idea: can the one evaluation of the colouring polynomial at q=-1 count acyclic orientations, i.e. does a(G)=(-1)^|V| P_G(-1) for every such graph? This is an exact counting identity, neither a claim about finding an optimal algorithm nor a predictive association. A finite counterexample is a labelled graph and the two different exact totals; a proof needs a bridge for arbitrary G.

The small instance is the triangle with labelled vertices 1,2,3 and edges 12,23,31. Direct orientations are eight 3-bit strings, of which exactly two are directed cycles. The counting polynomial is q(q-1)(q-2). A negative evaluation here is arithmetic evaluation of a polynomial, NOT literal colouring with a negative number of colours.

## B/N — Actual lookup and decision

Search date 2026-12-25 UTC. Alternate terminology: DAG orientations / cycle-free edge directions; chromatic polynomial negative evaluation / graph-colouring reciprocity. Two live searches:
1. Richard Stanley 1973 acyclic orientations graphs chromatic polynomial negative one theorem pdf
2. acyclic orientations chromatic polynomial reciprocity Stanley theorem graphical hyperplane arrangements regions primary paper

I opened the original publisher record and original author's paper scan. Richard P. Stanley, *Acyclic orientations of graphs*, Discrete Mathematics 5 (1973), pp.171–178, Corollary 1.3, gives this exact identity, as a consequence of Theorem 1.2 for all nonnegative integer parameters. Section 1 explicitly assumes no loops or multiple edges, matching my domain. The formula, label convention (orientation equality by actual edges, rather than automorphism classes) and exact domain agree. There is no separating mathematical difference. The paper's more general result counts compatible orientations and vertex maps.
- Publisher: https://www.sciencedirect.com/science/article/pii/0012365X73901088
- Original paper, especially §1, theorem 1.2 and corollary 1.3: https://sites.math.washington.edu/~reu/papers/current/jair/acyclic.pdf

Per page, STOP/KNOWN; a broad forward/backward citation chase is unnecessary once the exact stronger original result is located. I therefore did not label this new research. I continued the remaining paper exercise solely to test the page, not as a plan to rediscover the theorem.

## R/T — Hand checks and distinct obligations

Proposed rival: enumerate 2^m orientations and reject cycles; representation alternative: compute P_G symbolically by deletion-contraction and evaluate at -1. These predict the same answer (no possible separator if the theorem holds); they have distinct workloads and evidence obligations. For the two extra examples I recorded predictions from the known identity before hand-counting edge directions; these are post-lookup checks, not independent blind discovery predictions.

| Graph | Prediction from polynomial | Hand direct reason |
|---|---:|---|
| K3 | 6 | 8 orientations less two cycles = 6 |
| Path P4 | 8 | All 2^3 orientations admissible because no undirected cycle |
| Cycle C4 | 14 | Of 2^4 orientations, exactly two go consistently around the square |

The P4 polynomial q(q-1)^3 gives +8 at -1. For C4, deletion-contraction on one edge leaves P4 and contracts to K3; P_C4(-1)=8 - (-6)=14. Thus the two routes agree. K3's direct test rejects the tempting wrong formula 2^m (8), but does not separate the correct methods' predictions. Their differing witness obligations are the relevant distinction.

## E/F — Evidence, budget, stopping

For a finite refutation, record the graph, a complete orientation list with acyclicity decisions, and an independently derived exact chromatic polynomial. For a universal theorem, prove that a(G) and sign-adjusted P_G(-1) share edgeless bases, disjoint-union multiplication and edge deletion/contraction recurrence. The source paper provides this, stronger than the proposed count identity alone. Contraction creates duplicate edges; when the domain is simple graphs, coalesce duplicates. The nontrivial mathematical part is the bijection between the orientations admitting both edge directions in the deletion graph and suitable orientations of its contraction. A finite checker on orientations cannot by itself establish completeness of that arbitrary-graph bridge.

A possible future comparison (NOT proposed as a new discovery search today) would cap both routes at all 2^(4 choose 2)=64 labelled graphs on four vertices; no orientations exceed 64 per graph. Direct exhaustive enumeration over the panel is sum over m of binomial(6,m)2^m = 3^6 = 729 orientation candidates, each requiring a finite cycle test. Deletion-contraction has at most two branches per edge and at most six initial edges, hence a crude full tree bound of 127 calls per graph before memoization/symmetry; actual costs differ. The exact source theorem already makes the new search redundant, so STOP rather than use this exercise to claim either algorithm faster. A new task would need to name a distinct efficiency claim, fix algorithm and output requirements, or seek a new mathematical extension; the current identity is known.

No second reader was recruited, so step 15's independent critic was not completed. My own critical objection is the equivalence convention: if orientations are quotient classes under automorphisms, even K3 has fewer classes than its six orientations. This is why it was fixed at the beginning. A second concern is interpreting q=-1 as a literal colouring count, ruled out by the polynomial definition.

## Seven signs and critique of the page

- A=Y: exact object, claim, refuter.
- B=Y: exact nearest primary result opened and domain matched.
- R=Y: distinct mathematical representations exist.
- T=Y if the page means different obligations (finite orientation list versus polynomial recurrence); N if it means a disagreement between their predictions. Correct methods cannot disagree, and the page explicitly allows obligation separation.
- E=Y: evidence and completeness obligation known (published theorem; not re-proved or kernel checked here).
- N=N: exact claim already published.
- F=Y: bounded prospective test, stopping reason and potential renamed question; no new search justified.

The page led rapidly to STOP/KNOWN rather than demanding a novel claim. This is the right result for a deliberately plausible but known idea. It did not tell me how much distinct evidence is enough to mark B=Y in a genuinely unresolved case (e.g. when the closest theorem is behind a paywall, or a literature search is inconclusive). More useful guidance would distinguish “exact positive match,” “one hypothesis unverified,” and “bounded negative search,” with a fixed time/query budget for working mathematicians. A second small issue is that the seven-sign labels are not summarized in a single legend at the verdict; T's predicted-vs-obligations distinction is useful but worth explicitly recording. The instruction to seek independent criticism assumes a reader is available; mark reader status separately rather than imply self-criticism is independent. For a discovered exact known claim early, the page could explicitly say to stop immediately after verifying the domain (no need to fill the whole day).

No new mathematics, implementation comparison, independent proof replay, or productivity measurement was established. This single STOP case tests one branch of the page, not calibration of its GO/PIVOT decisions.
