# 0264: what I expect, written before REPORT.md was opened

Known beforehand: the card (two programs, n at most 17), HANDOFF.md, COMMANDS.txt, the price table E3-b. REPORT.md, scripts and data not yet read.

**Claim, in my words.** G is a simple graph on {0..n-1}. A state (P, s) holds the set P of vertices adjacent to all s chosen ones.
Raw: f(P,s) = s if P is empty, else the larger of f(P\{v}, s) and f(P & N(v), s+1) for a chosen v in P. f(V,0) is the clique number.
Pruned: colour G[P] properly with c colours; a clique inside P has at most c vertices, so when s+c <= best the state can be dropped.

**What proves it.** (1) Induction on |P|: each clique inside P either misses v or contains it; both sides shrink P.
(2) Colour classes are independent sets, so one vertex per class at most. (3) `best` is attained by a clique already seen, and dropping a state
never loses a clique larger than `best`. (4) Every P stays inside the common neighbourhood. (5) Termination by |P| falling, and a depth bound linear in n.
Necessary premises: symmetric matrix, zero diagonal (a loop at v would let v be chosen twice), entries 0/1, row lengths right.

**What a program must show.** The result equals an independent brute force on all graphs up to n=5 or so and on random ones; exact W and C from the
reference evaluator, not from a model alone; refusal or a stated precondition for a bad matrix; n=0 gives 0 and n=1 gives 1.

**Values I expect.**
- Each clique (empty one included) is visited exactly once by raw: Q visits. The complete graph gives 2^n, the empty graph n+1.
- Paley 5: histogram 1,5,5, Q=11, answer 2. Paley 13: 1,13,39,26, Q=79, answer 3. Paley 17: 1,17,68,68, Q=154, answer 3.
- Random p=1/2: E[Q] = sum C(n,k) 2^(-k(k-1)/2): n=17 about 195; n=100 about 2.77e5; n=134 about 1.52e6 (computed below in check_formula.py).
- The size of a random run varies: E[Q] grows like n^(c log n), not like 2^n; worst case is 2^n.
- Paid events are linear in Q plus a term for each candidate scanned: a closed formula in Q, sum of |P|, and matrix reads should exist.
- Colouring costs at least a quadratic number of paid events at each visit in |P| (each vertex against earlier members of a class),
  so for small n and sparse graphs raw wins; on dense graphs raw is exponential with a larger base, so colour must win from some n on.
  On the complete graph K_n colour prunes everything after the first descent: about n visits against 2^n. My guess: crossover on K_n near n=8 to 12.
  A sentence "colour never wins" can therefore hold only for a fixed panel, never as a law.
- At 8.64e10 events a day, with 20 to 50 events for each clique and candidate: raw ends within a day on random graphs up to several hundred vertices;
  worst case about n=30.
