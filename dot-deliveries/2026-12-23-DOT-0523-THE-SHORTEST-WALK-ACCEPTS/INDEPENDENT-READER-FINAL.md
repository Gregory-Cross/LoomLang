# 0523 final independent statement-only retest

Standing: read only updated `delivery/STATEMENTS.md`, not the proof, implementation, theorem bodies or kernel logs. Earlier reader remains separate. Results below are logical controls against the claims in the current text, not executable evaluator or kernel tests.

## Repeated controls against trichotomy

| Typed graph | FiniteAnswer | NoPathAnswer | NegativeAnswer |
|---|---:|---:|---:|
| n=2, s=1, t=2; loop 1→1 at 0, edge 1→2 at 5 | yes, value 5 | no | no |
| n=3, s=1, t=2; 1→2 at 5, 1→3 at 0, loop 3→3 at −1 | yes, value 5 | no | no |
| same, add 3→2 at 0 | no | no | yes |
| n=1, s=t=1, empty graph or 0 loop | yes, value 0 | no | no |
| n=1, s=t=1, −1 loop | no | no | yes |
| n=2, s=1, t=2, no edges | no | yes | no |

The first graph has arbitrarily long optimal walks: k zero loops followed by the edge. There is a short optimum of length 1. The second graph has an irrelevant reachable negative cycle; the edge 1→2 alone is the sole s→t walk, and the relevant internal edge satisfies P(2)−P(1)≤5 with P(1)=0,P(2)=5. The third graph has walks of cost −k, for integer k≥0, so for each integer B take k=max(0,1−B). The same argument applies to the negative loop in the fifth row. In the fourth row the empty walk is a valid optimal walk, has length 0=n−1, and should require no indexed positive edge ID. The sixth gives the clean unreachable mode control. These are classifications and resulting mathematical values; actual certificate encodings and exact price witnesses were not constructed or tested by this reader.

## Exhaustion and mutual exclusion

For finite typed G with explicitly valid endpoints, either there is no s→t finite walk, or there is such a walk. In the reachable case either a negative closed walk is on a route s→t or not. The latter is the nonnegativity premise of shortestExists/potentialsExist; graphEncoding supplies a finite selector-0 positive result at some exact price. The other alternatives have graphNoPath and graphNegative. This is the correct exhaustive split, with no assumed global absence of negative cycles. The new encoding claim (statement 5) explicitly fills the existential bridge that was open in the previous statement-only review.

For pairwise exclusion, no-path contradicts any actual witness walk, and an attained finite minimum m contradicts unboundedness by taking B=m. No-path vs unbounded also contradicts the latter at any B. Note that uniqueness of Returns *within one encoded q* does not by itself establish exclusion between different certificates q for the same graph. The necessary bridge is whole-run soundness of each positive mode result for its preserved graph; only then can the incompatible mathematical cases rule out coexistence. Statement 8 appears to assert this explicitly when it says that finite optimality quantifies all finite walks, no-path excludes all and unbounded gives arbitrarily cheap walks. I would make the finite positive whole-run theorem independently visible in the public statement list, parallel to shelfNoPathRun and shelfNegativeRun. As currently written the finite soundness bridge is stated in 8 but unlike 6–7 not separately named; do not read finiteCertificateAccepts alone (a sufficient-premises acceptance proposition) as the whole-run soundness theorem.

The length bounds in graphNegative are mathematically plausible: decompose a negative closed walk into simple directed cycles by deleting repeated-vertex segments; at least one has negative cost and length ≤n. Each vertex of that cycle lies on a route from s to t, and prefix/suffix can be shortened by forgetting repeated vertices, without any need to preserve their costs (only reachability is required). Thus length ≤n−1 on each side. Repeating the negative cycle dominates both finite connector costs. No assertion of a negative simple cycle merely from a source-reachable but target-irrelevant cycle should occur.

## Exact boundaries

- Confirm 'each typed graph' in graphTrichotomy abbreviates finite graph with canonical signed weights, explicit n,s,t and **both** valid endpoint ranges; statement 5 already spells this out. Reflexive reachability must include the empty route when s=t. The optimum is over all finite legal walks, not just those fitting short certificates.
- Quantifier is ∀ eligible graph/endpoints, exactly one of three **existential certificate predicates**. The certificates preserve the original graph including edge-row identities where the program uses them, not just a graph of coalesced equal edge values. Existential exact price means there is a run witness p for an appropriate certificate. It is not a guarantee for every supplied q, every funded/unfunded start, every grant, or any particular observer, wire record or scheduler. Invalid/misaligned certificates can refuse without discrediting the graph classification. It also does not establish uniqueness of certificate, execution price or path. The three outcomes are mutually exclusive, not three outputs of a single unchanged start.
- Whole-run statements 6–7 are conditional on actual Runs of typed selectors producing the corresponding positive return. They properly exclude refusal, interruption, malformed data and arbitrary grants. Ordinary positive finite output must likewise imply optima for the preserved graph, rather than merely that given arrays and localBool check. A finite certificate with ap,bp canonical must encode the actual optimal signed value; at s=t in the finite case that is zero (empty sums), so the canonical pair is (0,0). An actual selector-0 certificate need not be presumed successful because a graph admits one.
- No resource values were quoted; existential exact return prices are not cost upper bounds or estimates. No runtime, portability, installed-system, wire-record, external replay or compiled agreement claims follow from these statements alone.

Verdict: **PASS WITH NITS** on statement scope. Prior controls and additional no-path control agree with the expanded trichotomy. Clarify the separate finite positive whole-run soundness bridge and endpoint convention in the public statement list; these are scope/communication questions from the summary, not demonstrated theorem bugs. No proof checked.
