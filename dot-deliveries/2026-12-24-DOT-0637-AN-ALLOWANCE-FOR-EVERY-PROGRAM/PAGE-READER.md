# Independent page-only allowance reader (0637)
Read only delivery/PAGE.md SHA-256 feb0da50f7ffdbc54bf62e867e49e2be24a630efa4eafca71c49a48ad0a94, at 2026-12-24T18:24:09Z. No author implementation, tests or price code consulted. The following semantic certificate inputs and arithmetic are frozen for replay; the page does not specify the raw nesting, field numbering, signed encoding or result tags, so an author must encode these without changing their mathematical content. M is taken over certificate data, not the offered resource grant.

### A: directed one-edge shortest walk with cost 2
n=2, edges indexed 0:(0,1,2), s=0,t=1, path edge IDs [0], claimed distance 2. All vertices are reachable from s and can reach t, so S=T={0,1} (indicator vectors [1,1]), P=[0,2] as distance-from-source potentials satisfying P[v]≤P[u]+weight. Forecast acceptance of finite distance 2. No other path exists.
- n=2,m=1,p=1,M=2. D=bits(max(6,3,2,2,4×2))=4; b=bits(20)=5.
- Count vector (1338,105,15,104,29,30,1,2).
- Work contributions (1338,1050,75,4160,1247,1260,6,32); sum 9168.
- Construction contributions (0,0,60,208,116,120,2,8); sum 514.
- Forecast sufficient grant (9168,514), not exact spend. Coincidence with page cost1 example follows from unchanged D.

### B: directed positive triangle shortest walk through intermediate vertex
n=3, ordered edges indexed 0:(0,1,2), 1:(1,2,3), 2:(0,2,6); s=0,t=2, path IDs [0,1], claimed distance 5. All vertices reachable/co-reachable, S=T={0,1,2} indicators [1,1,1], P=[0,2,5]. Potential inequalities hold: 2≤2,5≤2+3,5≤6. Direct edge costs 6, two edges cost 5, no other directed s-t walks. Forecast acceptance finite 5.
- n=3,m=3,p=2,M=6. D=bits(max(6,4,4,3,5×6))=5;b=bits(24)=5.
- Count vector (2052,169,20,160,47,51,1,3).
- Work (2052,2028,120,7040,2256,2397,7,57), sum 15957.
- Construction (0,0,100,320,235,255,2,12), sum 924.
- Forecast sufficient grant (15957,924).

### C: plane embedding of an undirected 4-cycle
n=4, ordered undirected edges [(0,1),(1,2),(2,3),(3,0)]. Darts in order [(0,1),(1,0),(1,2),(2,1),(2,3),(3,2),(3,0),(0,3)], each adjacent pair reverse mates. Rotations at vertices 0..3: [[0,7],[1,2],[3,4],[5,6]]. Faces as directed boundary walks: [[0,2,4,6],[1,7,5,3]] (interior and exterior). The forest has one root vertex0 with self-parent, others parents [0,1,2] respectively (tree edges 0,1,2; depths 0,1,2,3). Both face cycles follow rotation-after-reversal; every dart lies in exactly one rotation and one face. Euler is 4−4+2=2 for the connected graph. Forecast accepted planar certificate.
- n=4,m=4,h=2,R=8,F=8,z=1. All identifiers ≤7; using M≤8 (if a count appears) leaves same D. D=bits(8×8+8)=bits(72)=7; b=bits(32)=6.
- Count vector (5024,497,75,385,149,0,1,0).
- Work (5024,7952,600,21560,9238,0,9,0), sum 44383.
- Construction (0,0,525,770,1043,0,2,0), sum 2340.
- Forecast sufficient grant (44383,2340).

### Interpretation and gaps
All forecasts are conditional on the stated shape and correct ordinary encoding, sufficient mathematical work and construction, no interruption. Page-only I cannot assert exact projection text/Boolean code or exact spend. The count vector is an upper bound, not the reached sequence; one below this bound need not refuse. Missing raw schema includes the forest-row columns and orientation/numbering convention, shortest S,T,P meanings and signed naturals encoding, where input integer M is measured (mathematical vs encoded integers), and the return format. A short worked schema for A or C would enable a visitor to build the document independently. The stated D values are stable if small bounded tags/counts occur, except if an encoding chooses larger integers; report encoded M before replay and recompute if necessary. The source hand-proof and final kernel join are explicitly pending: this paper arithmetic checks the formulas for three independently designed inputs and the mathematical certificates, not the underlying bound proof or any actual evaluator outcome.
Forecast frozen: 2026-12-24T18:25:00Z
