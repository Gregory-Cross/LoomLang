# Expected, written from PAGE.md only

Problem: vertices 1..n, edges e=(from,to,length) with integer length, loops and parallel edges allowed, query s,t.
D(s,t) = infimum of lengths of finite walks s->t (the empty walk counts when s=t).

## What a correct checker must test
Input: n>=1 or empty graph refused; 1<=s,t<=n; every endpoint in 1..n (index 0, n+1, tuples refused); every length a pair
(p,q) of naturals, canonical: p=0 or q=0. (p,q) both nonzero, triples, naturals, singletons: refused, or a stated value p-q.
- shortest(d): a walk of edge numbers in 1..m, head-to-tail, from s to t; if empty then s=t. Its cost = d.
  S mask of length n with s in S, no edge from S out of S. T mask of length n with t in T, no edge into T from outside T.
  For each edge with BOTH ends in S and T: P(to)-P(from) <= length. P(t)-P(s) = d.
- no-path: S has s, has not t, forward closed over every edge.
- unbounded: prefix walk s->v, NONEMPTY closed walk at v with cost < 0 strictly, suffix walk v->t.
The answer kind and evidence kind must be tied. Mask entries exactly two values; anything else refuses.

## A complete theorem
Soundness: accept shortest d => D=d and attained. no-path => no walk s->t. unbounded => for every B a walk s->t of cost < B.
Completeness: for every well-formed graph exactly one of the three holds, and a certificate for it is accepted.
 (finite: S=reachable, T=co-reachable, P(v)=dist(s,v) on S and T. That exists since every cycle in S and T is non-negative.)
Totality: every input value, well formed or not, ends with accept or refuse given enough grant; no stuck end that reads as an accept.
Degenerate cases that must be right:
- s=t with empty walk: optimum 0 only if no negative closed walk through the region; a negative loop at s gives unbounded.
- s=t: no-path must never be accepted.
- m=0; n=1; loops of weight 0 (accepted under potentials), weight <0 (refuse any potential), weight >0.
- zero cycles never certify unbounded; an empty cycle never does.
- negative cycle unreachable from s, or not reaching t: shortest/no-path must still be provable; unbounded refused.
- parallel edges: potential inequality for each of them, not for a representative.
- unreachable vertices: their potential is free; but must be of the right shape (page: "just a checked integer").
- s not in T or t not in S: then S and T hold no whole walk; a witness walk inside contradicts closure, so harmless.
- a walk may repeat edges; walk longer than n or m must be allowed (or limit stated).
- potentials and lengths far beyond 64 bits.

## Where it could break (guess)
1. Non-canonical (p,q): compare by components rather than by cross addition; d reported as noncanonical (3,1) vs (2,0).
2. Suffix or prefix ends not tied to the cycle's vertex, or the cycle not closed.
3. Edge number 0 or m+1: a get outside a tuple is an end of failure, not a refusal; must not be an accept.
4. Closure tested over only a part of the edges, or masks longer/shorter than n.
5. Vertices with mask 0 but touching a region edge skipped wrongly; s missing from S or t missing from T.
6. Output of the refused case (false/none) confused with failure. The page says "false or none": two refusals, to be told apart.
7. An extra component in a certificate, edge or graph tuple silently ignored.
8. "One component zero" could mean exactly one: then 0=(0,0) would be refused; should be at least one.
Wed Dec 23 09:43:38 UTC 2026
