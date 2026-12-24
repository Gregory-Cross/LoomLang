# What must be checked, and what follows from a yes

Written before B's program or proofs were opened (only its list of file names and its commit title had been seen).
INFERENCE throughout: these are my own derivations.

**Words.** A graph on `n` points: a symmetric relation "joined" on `{0,…,n-1}`; the diagonal carries no meaning.
A *clique* of size `s`: `s` distinct points, all pairs joined. An *independent set* of size `t`: `t` distinct points, no pair joined.
`P(n)`: every graph on `n` points has a clique of size 5 or an independent set of size 5.
`R(5,5)`: the least `n` with `P(n)`.

**Upward closed.** If `P(n)` and `n <= m` then `P(m)`: restrict the graph to its first `n` points.
Contrapositive: one graph on 42 points with neither kind refutes `P(42)`, hence `P(n)` for every `n <= 42`.
So every `n` with `P(n)` is at least 43. This step is needed; `not P(42)` alone doesn't bound the least `n`.

**Does it need that `R(5,5)` exists?** It depends on the statement.
- "every `n` with `P(n)` is at least 43", or "if `r` is the least element of `{n | P(n)}` then `43 <= r`": no.
- `43 <= sInf {n | P(n)}` in the natural numbers, where the infimum of the empty set is 0 by convention: yes, one needs
  that the set isn't empty (Ramsey's theorem; `C(8,4) = 70` serves for 5,5).
- The first form would also hold vacuously if no `n` had `P(n)`. It then says less than it seems to. A page should say
  that existence is Ramsey's theorem (1930) and isn't shown by the run.

**What a program must check**
1. The input describes a graph: right number of rows, right width, entries 0 or 1, symmetric. A program that reads only the
   entries `i < j` may skip symmetry, but its theorem must then speak of the graph those entries define.
2. For each of the `C(42,5) = 850,668` increasing five-tuples: at least one pair joined and at least one pair not joined.

**What it may leave out**
- the 120 orders of each five points, and five-tuples with a repeated point;
- the diagonal, if no five-tuple reads it;
- every five-tuple above a prefix that already has a joined pair and an unjoined pair;
- by a symmetry of the graph, all but one five-set from each orbit, but then the symmetry itself must be checked
  (one permutation: 861 pairs) and the theorem must use it;
- any argument that the graph is well known, where it came from, or how it was found.

**What follows from a yes:** `not P(42)`, so `R(5,5) >= 43`. Nothing about 43 points, no upper bound, nothing on
uniqueness, no new mathematics (Exoo, 1989).
**What follows from a no:** only that this graph fails. It doesn't show `P(42)`. A useful no names five points, and those must be
distinct and of one kind; that is a separate claim (soundness of the no) and needs its own proof or check.

**What a theorem about the program must add:** that the program's yes implies the statement for the graph *given as input*, for every
input or at least this one; that the run really had that input; and that the record's yes is the program's yes. A compiled run gives the
last by trust in the compiler, not by proof.
