# A shortest path with a proof that nothing is shorter

A route proves that a distance can be reached. A **potential** proves that none is shorter. Here edges are directed; their lengths can be positive, zero or negative. We minimize over walks, with repeated edges allowed. This is why a relevant negative cycle may mean there is no minimum.

## A small graph with a trap

```
edge ID   from→to    length
   1        1→2        +2
   2        2→4        +3
   3        1→4        +8
   4        1→2        +4    (parallel edge)
   5        1→3        +1
   6        3→3        −1
```

Query 1→4. The walk using edges 1,2 costs 5. The negative loop at 3 is reachable, but there is no way from 3 to target4. Let S={1,2,3,4} be forward closed (all outgoing edges remain inside), and T={1,2,4} backward closed (all predecessors remain inside). Every 1→4 walk must stay in S∩T={1,2,4}. Assign potentials P(1)=0, P(2)=2, P(4)=5; the unused P(3)=0 is just a checked integer.

For every edge inside that relevant region we check `P(to)−P(from)≤length`. Edges 1,2 attain equality, edge3 has 5≤8, edge4 has 2≤4. Sum these inequalities along any walk: all internal potential terms cancel, so any 1→4 walk costs at least P(4)−P(1)=5. The displayed walk attains 5. This is an exact proof of optimality, not a heuristic.

The other parallel edge would give a valid but longer walk (4,2) cost7. If we try P(2)=4,P(4)=7 to justify it, edge1's constraint fails. Keeping the correct potentials instead fails equality with the claimed witness's cost. An independent reader tried both false certificates and the direct edge3 cost8, and the actual checker refused all three.

## Two other sorts of answer

**No path.** Supply a set S containing the start, excluding the target, with no edge leaving S. That proves no walk can leave S, hence the target cannot be reached. It is a checked cut, not merely a search that found nothing.

**Unbounded below.** For query 1→3 above, supply prefix edge5, strictly negative cycle edge6, and empty suffix to target3. Repeating edge6 makes the cost 1−k, with no minimum. For 1→4 that cycle alone is not enough; the checker requires a real suffix to target4 too. If the negative cycle cannot be reached from the start, it also cannot certify an unbounded answer. Zero-weight cycles are not strictly negative.

For start equal to end, the empty walk costs zero. It proves optimum zero if relevant potentials hold; if we add edge7 (3→1 length0) above, the query 1→1 is unbounded below via edges5, repeated6, then7, beating the empty walk.

## The Loom checker

The input is `(n, s, t, G, c)`: n≥1 vertices numbered 1..n, start s, target t, the tuple G of edges `(from, to, (p,q))`, and the certificate c. Edge IDs are positions in G, from 1. An integer is a pair (p,q) of naturals with p=0 or q=0, and 0 is (0,0). The certificate is one of

| c | Meaning | Limits |
|---|---|---|
| `(0, S, T, P, path)` | S and T: n marks 0 or 1. P: n integers. path: edge IDs from s to t | P(s)=0, path has at most n−1 edges |
| `(1, S)` | the cut, n marks 0 or 1 | none |
| `(2, v, prefix, cycle, suffix)` | edge IDs from s to v, from v back to v, from v to t | at most n−1, n and n−1 edges; cycle not empty |

These limits lose no answer: whenever an answer holds, it has a certificate inside them (PROOFS.md). But a correct argument outside them is refused, for example a shortest walk with an extra loop of length 0 or potentials with P(s)=3. So a refusal never says that the claim is false.

Input is a graph, query and certificate. Signed integers are exact natural pairs (p,q) denoting p−q, e.g. −1=(0,1), with one component zero. Adding two components and cross-adding to compare requires no division, float or signed machine primitive. Check every edge ID and endpoint, every mask/potential entry, every connector and walk; nothing has to trust the person who proposes a certificate. The result states the proven conclusion: `shortest.0(⟨p,q⟩)`, `no-path.0(⟨⟩)`, or `unbounded.0(⟨⟩)`. A refusal (false or none) is not a positive answer; exhausting resources is unknown, never proof.

Independent hand reader: ten actual Linux reference-evaluator purchases on their frozen graph and false routes agreed with their advance mathematical predictions (four valid accepts, six refusals). On the small two-parallel-edge example the actual author run proves distance 2 with 4,919 work units and 293 construction cells; prices are logical resources, not host elapsed time or memory. All ten primary graphs and all 276 wrong inputs returned expected results in actual Linux runs. Exact model ladder fits ten-million work at n=1,965, but native private-record capture caps at n≥64 on the declared grid; actual n32 is the largest completed scale case. See REPORT.md and PRICES.md.

This is the elementary potential/cut/negative-cycle certificate method, with Bellman-Ford used only by the host proposer to find witnesses. The E3 checker does not solve by search, and no claim of a new theorem is made. Exact run on Linux by Dot with the old regular a3b-pair reference evaluator; installed Windows or compiler qualification not run. See PROOFS.md for the three complete arguments, COMMANDS.md for replay.
