# Independent reader 0517: scope and three stress cases

Scope of my check: I read only CONVERSE.md and the final statement of shelfShortestRun (ShelfSound.lean, lines 40–44). I did not inspect the proof body, prior theorem bodies, original program, test data, encoders or canonical answer. Thus mathematical stress cases below are independent paper checks, not actual Runs or Lean replay.

## What the theorem does and does not say

The supplied statement assumes `q : Input`, an actual `Runs program σ q.encode k o`, and `o.result = .returned (finiteResult a b)`. Its conclusion is threefold: `Walk q.edges q.s q.t q.path`, `cost q.path = (↑a : Int)-(↑b : Int)`, and `∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other`.

This is a conditional soundness statement, not totality of Runs, not an existential encoder or completeness result, not a theorem about refused/cut outcomes, and not itself a theorem of noPath/negative. It quantifies only over whatever Lean predicate Walk denotes; the statement alone does not specify whether the representation includes repeated vertices, distinct parallel-edge IDs, and every arbitrary finite directed walk. Since cost takes a path alone rather than the graph, I cannot verify from the statement how the path supplies the weights, whether forged weight fields are ruled out by Walk, or how encoded edge IDs correspond to it. These are exact boundary facts to inspect before claiming the theorem establishes the fully indexed graph interpretation. Likewise I cannot confirm Input's representability of all n≥1 graphs or exact natural bounds, selector, canonical signs, and actual program identity. CONVERSE asserts these facts in prose, but the theorem statement alone does not establish them.

## One combined discriminating example

Vertices 1..5, s=1,t=3. The ordered edges (source,target,integer weight) are:

| index | edge | weight |
|--:|--|--:|
| 1 | 1→2 | 5 |
| 2 | 1→2 | 2 |
| 3 | 2→2 | 0 |
| 4 | 2→3 | -1 |
| 5 | 1→4 | 0 |
| 6 | 4→4 | -1 |
| 7 | 5→5 | -2 |
| 8 | 5→3 | 0 |

R = {1,2,3,4}; Q = {1,2,3,5}; H=R∩Q={1,2,3}. Suggested Boolean masks S=(1,1,1,1,0), T=(1,1,1,0,1). P=(0,2,1,0,0) with canonical signed pairs ((0,0),(2,0),(1,0),(0,0),(0,0)). Candidate indexed walk [2,4] has cost 2-1=1; signed sums (2,1) before the final equality. Bound 2≤n−1=4. All four endpoint mask entries are 1, P(s)=0, target equality 2+0=1+1.

Independently evaluate all eight closure checks:
- For 1 and 2, both forward and backward implications hold (both endpoints in both masks). Inequalities: 2≤0+5 and 2≤0+2.
- For 3, closures trivially hold; inequality 2≤2+0.
- For 4, closures hold; inequality 1≤2−1.
- For 5, forward holds (1 and 4 in S), backward antecedent false (4 not in T); inequality not applicable.
- For 6, forward is true and backward antecedent false; no inequality. If imposed globally, 0≤0−1 is impossible; this is the first separating edge for a globally constrained potential.
- For 7, forward antecedent false, backward true; no inequality. A variant that checked only the T mask would fail 0≤0−2.
- For 8, forward antecedent false, backward marks both 5 and 3; inequality not applicable.

This is a certificate meeting the finite guards described in CONVERSE; it is not a checked Input.encode term or an observed actual return. Under the stated guards its shortest result would carry the canonical pair (1,0).

### 1. Parallel edges

[1,4] also is a legal s-t path, but has cost 4. The proposed [2,4] has cost 1. A certificate referring to endpoint pair (1,2) without ID or weight provenance is insufficient: both edges have identical endpoints and different costs. The converse specifically retains edge-list indices, so it distinguishes them. Raising P(2) to 5 and proposing [1,4] would fail edge 2's inequality 5≤0+2. Under a Lean encoding that silently collapsed parallel edges to one arbitrary edge, the broad multigraph claim would fail here, even if the theorem statement remained true for its own predicate. Need the Input.encode and Walk/cost definitions to check that boundary. This example is not evidence of an actual collapse.

### 2. Zero cycle

[2,3^k,4] has valid endpoints and cost 1 for every k≥0. For k=3 this walk has length 5>n−1, and hence need not itself pass the witness-length guard. The simple indexed witness [2,4] remains acceptable. The soundness theorem's lower bound must cover all such walks for the advertised arbitrary-walk claim; merely covering candidate witnesses ≤n−1 would be a narrower statement. The mathematical proof works: removing any number of repetitions of edge 3 leaves weight unchanged, and the inequality telescopes regardless of length. No uniqueness should be inferred. Zero self-loops are the smallest such repeat, and no strict potential inequality may be required. If the relevant self-loop's weight changes from 0 to -1, the potential necessarily fails (P(2)≤P(2)−1), and concatenation makes costs 1-k arbitrarily low. This single-edge control distinguishes zero from genuinely negative relevant cycles.

### 3. Irrelevant negative cycles

Vertices 4 and 5 each have a negative self-loop, respectively reachable but unable to reach t, and able to reach t but not reachable from s. Neither is in H. No s-t walk can include either vertex: any such walk supplies both a prefix from s and suffix to t. Both cycles correctly avoid the inequality. The certificate would fail under a blanket graph-negative-cycle rule, even though the true shortest cost is 1. Conversely, adding an edge 4→3 makes vertex 4 relevant: the previous T mask violates backward closure at that edge, and any valid T/S must include 4. Then the negative self-loop prevents a finite certificate. The same argument applies if we add 1→5. This tests that the guards cannot simply hide a relevant cycle by choosing undersized masks.

## Mathematical appraisal

For any accepted masks with both endpoints marked, forward closure propagates the S mark along a proposed arbitrary s-t walk from s. Backward closure propagates T along that walk from t, so every walk vertex belongs to both. Sum the edge inequalities on that walk (including every repeated edge separately), telescope, and use P(s)=0 to prove its cost ≥P(t). Exact signed equality on the indexed representative implies its cost=P(t). This argument does not depend on the masks being minimal; overly generous masks can only reject otherwise feasible witnesses, not admit a falsely low bound.

The converse establishes the existence of correct masks via exact reachability and the existence of an optimal simple representative by deleting nonnegative closed subwalks. Given any finite walk ending in v∈H, every vertex lies in H since it can continue from v to t. By recursively removing repeated vertices, a negative closed walk in H would force at least one negative simple cycle there, so the stated absence of negative cycles guarantees no cost increase on removal. A simple representative has at most n−1 edges, including the empty representative when s=t. Finitely many indexed simple walks on a finite edge list suffice to take an integer minimum. Edge potential inequalities follow by extending a minimum path and then removing any repeat. The mathematical existence proof passes these tests. No counterexample found to that graph-theoretic proposition.

However CONVERSE's program-completeness claim adds a separate proof bridge: every valid abstract graph, masks, potential and path need to be encodable, the guard definitions must accept those values, the actual evaluator must take the claimed branch, and there must exist sufficient finite allowance and relevant no-interruption schedule. The theorem's actual-run hypothesis cannot establish these. In particular there is no evidence within my restricted read that the program accepts the eight-edge test, that actual finiteResult payloads are canonical, or that the proof is kernel-checked. Exact limitation, not a claim of fault.

For other modes: reachable-mask no-path certificates are mathematically valid only when t is unmarked despite forward closure and s marked. A negative certificate with prefix, nonempty negative closed walk, and suffix in the same graph is likewise sufficient by repetition. The converse describes a bounded simple negative cycle and outer paths. These mode statements are disjoint from the final selector-0 theorem under review and are not automatically certified by it. Demonstrating any actual program outcomes for them is outside my restricted read.
