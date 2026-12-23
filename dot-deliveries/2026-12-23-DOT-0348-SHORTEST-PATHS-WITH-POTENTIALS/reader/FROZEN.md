# Independent desk predictions (before checker read)

Directed multigraph vertices 0,1,2,3. Arc identity is explicit, not inferred from endpoints. Weights are signed integers. Empty walk permitted. Query seeks shortest walk (unbounded below if relevant negative cycle).

Graph G: arcs numbered in this exact order.
0: 0→1 weight +2
1: 1→3 weight +3
2: 0→3 weight +8
3: 0→1 weight +4 (parallel to arc 0)
4: 0→2 weight +1
5: 2→2 weight -1

Case A: s=0,t=3. Reachable {0,1,2,3}; can reach t {0,1,3}; relevant induced vertices {0,1,3}, arcs 0,1,2,3. Negative cycle [5] reachable but cannot reach t. Finite optimum +5, shortest walk [0,1]. A valid potential over relevant vertices p(0)=0,p(1)=2,p(3)=5 obeys every p(v)−p(u)≤w(u,v); equality p(t)−p(s)=5. Nonshortest valid walk [3,1] has cost +7 (or direct arc [2] cost +8). False certificate of optimality for [3,1] tries p=(0,4,7) at (0,1,3): p(1)−p(0)=4>2 on parallel arc 0, so reject. Alternate false certificate for direct [2] p=(0,2,8) violates arc 1 (difference 6>3), so reject. Valid optimum p=(0,2,5) supplied with nonshortest walk would fail equality, so reject even though all inequalities true.

Case B: s=t=0 in same G. Reachable {0,1,2,3}; can reach 0 only {0}; relevant induced vertex {0}, no arcs. Finite optimum 0, empty walk valid; p(0)=0. Negative cycle reachable but cannot return to target. Claim unbounded using [5] must reject, missing cycle-to-target route.

Case C: s=0,t=2 in same G. Relevant vertices {0,2}, arcs 4,5; unbounded below (reach cycle via [4], loop [5] repeated, empty suffix to target). Cycle weight -1; walk to t costs 1−k with k loops. Any finite p violates p(2)−p(2)≤−1. Claim finite with walk [4] and p(0)=0,p(2)=1 rejects.

Graph H: G plus arc 6: 2→0 weight 0. Case D s=t=0: relevant {0,2}, arcs 4,5,6; unbounded via prefix [4], loop [5] n times, suffix [6], weight 1−n. Empty walk valid but not optimal; finite certificate p(0)=0,p(2)=1 fails negative self-loop. This separates s=t always-zero shortcut from ordinary shortest-walk semantics.

These are desk deductions; actual checker result, input schema and permitted certificate encodings remain unknown.
