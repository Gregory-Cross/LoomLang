# PARTIAL — mathematical soundness proved; whole program implication conditional
SOURCE: pinned LoomLang base 4f07c55f64c65d85cfdf6802b48e21183f93eb77. Queue coordinator staged public inputs; all 186 manifest hashes independently matched. Kernel checks of signed mathematics, natural encoding, additional helpers lt and ineq including exact prices, and conditional join succeeded. All 25 actual shelf definitions compared including sites, local positions and call indices; 7 existing Edges definitions matched. Missing: unconditional proof of all remaining helper returns and top-level acceptance link, full pricing and converse theorem; no-path and negative-result soundness NOT RUN.

## Mathematical result and actual test
SOURCE: examples/09-shortest-walk/program.json and README finite, finiteEdge, walk, boundedWalk, check. Input tuple (n,s,t,G,c); vertices and edge IDs one-based. Signed pair (a,b) denotes a−b; canonical signed checker requires at least one component zero. Selector 0 certificate contains S,T,P,edge IDs. The finite branch checks S and T at both endpoints, P(s)=(0,0), forward closure of S and backward closure of T, and the potential inequality on every edge whose endpoints both lie in S∩T. Witness bounded by n−1, follows indexed directed edges from s to t; two natural sums accumulate positive and negative parts. Final cross-add equality checks their difference equals P(t); returns shortest.0(P(t)). It does not separately check each witness edge for equality: this follows from nonnegative slacks summing to zero.

INFERENCE: Every competitor walk lies wholly in S∩T by forward induction from s and reverse induction from t. Summing the inequalities gives P(t)−P(s) ≤ competitor weight. Witness equality gives the conclusion. Parallel edges, repeats, empty walks, negative weights allowed. Relevant negative cycles violate the inequalities; irrelevant cycles harmless. WalkMath.lean proves this in core Lean plus two natural cross-add equivalences over Int. #print axioms lists only propext, Classical.choice, Quot.sound as applicable. Independent reader PASS.

## Actual definitions
ShortestShelf.lean translates the 25 definitions with sites preserved; generate.py emits it. AuditShelf.lean uses the pinned checks/Audit.lean wrapper and Decode, compares whole Program by repr plus seven existing definitions. Initial declaration-order mismatch (zero definition differences) corrected to source order. Helpers.lean proves Edges.Has for actual program and lt_computes and ineq_computes including exact prices. No existing source or tests modified.

| Definition | Result on well-formed input | Status |
|---|---|---|
| eq,le,natok,vertex,signed,edgeValid,edgesValid | exact Boolean, endpoints and normal signed costs | existing Edges.lean proof applicable by edges_has; exact prices there |
| lt | x<y | new proved actual body with exact Edges.cmpPrice |
| ineq | b+ + a− + w− ≤ a+ + w+ + b− | new proved actual body with exact ineqPrice |
| forward | S(u)=1 implies S(v)=1 | OPEN |
| backward | T(v)=1 implies T(u)=1 | OPEN |
| maskLoop | remaining entries at most 1 | OPEN |
| mask | length n and maskLoop | OPEN |
| potLoop | remaining entries canonical signed pairs | OPEN |
| pot | length n and potLoop | OPEN |
| edgesForward | all remaining edges pass forward | OPEN |
| finiteEdge | forward, backward and ineq on intersection | OPEN |
| edgesFinite | finiteEdge on all remaining edges | OPEN |
| walk | processes IDs; returns current vertex and positive/negative sums | OPEN |
| boundedWalk | checks length then calls walk | OPEN |
| finite | finite result as above | OPEN |
| dispatch | selects finite/noPath/negative | OPEN |
| check | input shape/n,s,t/edges then dispatch | OPEN |
| noPath | forward-closed separating mask | OPEN |
| negative | walks to/from negative closed walk | OPEN |

Join.lean conditional_sound is kernel checked. It uses Computes over actual checkBody and explicit input encoding, not arbitrary Boolean checker. Nine individual missing return obligations (hypotheses, not axioms):
1 check_dispatch: successful check return implies dispatch same return.
2 dispatch_finite: dispatch return implies finite same return.
3 finite_masks: finite return implies S(s), T(t).
4 finite_edges: finite return implies edgesFinite at index 0 returned yes.
5 finite_walk: finite return implies boundedWalk returned a triple ending at t and both sums and emitted value agree with P(t)−P(s).
6 edgesFinite_forward: successful edgesFinite implies forward closure.
7 edgesFinite_backward: same implies backward closure.
8 edgesFinite_ineq: same implies signed inequalities on intersection.
9 boundedWalk_sound: returned triple implies actual edge-list walk and exact accumulated cost.
The theorem concludes same graph and endpoints, genuine path and emitted cost, shortest among all finite walks. Outer run lifting and inversion remain OPEN. Prices of other helpers NOT RUN.

## Refusals and plants
INFERENCE: A genuine shortest walk can be too long if it includes a zero cycle; or have too-low potential, bad masks, noncanonical signed representation, or insufficient grant. Actual runFor controls: n=2, 1→2 weight 2 and self-loop at 1 weight 0, path [loop,edge] length 2>1 returns option.none; n=2 edge 1→2 cost 2, path [edge], P(t)=1 returns truth.0; same edge represented (3,1) rather than (2,0) returns truth.0 (outside canonical encoding). Exact classification of all refusals OPEN.

Run on Linux by Dot using pinned core Lean E3 step/runFor, bound 40,000 steps, W=C=1,000,000. All 10 runs finished. Healthy control returns shortest.0(2,0) paid 3678/222, exactly shelf README. Three source-site mutations:
- finiteEdge.s056 true instead of ineq. Two parallel edges weights 2 and 1, claimed 2, P(t)=2. Original truth.0; plant shortest.0(2,0), paid 4422/267. Breaks edgesFinite_ineq.
- forward.s000 true. n=3 direct 1→3 weight 2 and 1→2→3 weights 0+1; S=[1,0,1], T all true, P=[0,0,2]. Original truth.0; plant shortest.0(2,0) paid 5462/338. Breaks edgesFinite_forward.
- finite.s125 true instead of endpoint equality. n=2 1→2 cost 1, P=0 at both, empty path. Original truth.0; plant shortest.0(0,0) paid 3318/199. Breaks finite_walk: actual path ends at s, not t.
These are executable falsifiers of missing operational hypotheses, not failures of a nonexistent unconditional operational proof.

Reproduction: COMMANDS.md. Build serialized, memory cap 8 GiB address-space, 60/90/120-second command timeouts and 300s build wrapper; no limit reached. No changes for Linux; additive Lean files only. Native compiler, full E3 audit of all theorem names NOT RUN.
