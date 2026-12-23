# 0330: what I expect (written before the author's proofs, freeze, report, tests and logs)

Read so far: the constructor `checker.py` (it holds the program, the claims and a price walker), the edition page E3 and `READER.md`. I opened `READER.md` before I knew that it is a second desk check with a proof idea in it; so my proof below is not fully blind to that page. Nothing else of the author was read.

## The input and the claims
Input (m, n, G, c). Left side 1..m, right side 1..n. G is dense (m rows of n entries 0 or 1) or sparse (m rows, each a strictly increasing list of right numbers from 1..n). c = kind(A, B); A has m pairs, B has n pairs, each pair (mate, mark), mate 0 = unmatched, mark 0 or 1. Kind 0 claims "largest", kind 1 claims "no matching covers the left side".

Answer `largest-matching` should establish: M = {(i, mate of i) : mate of i is not 0} is a matching of G, and no matching of G has more edges. Answer `no-complete-matching` should establish: no matching of G meets every left vertex. It says nothing on the right side; if n < m it is always true, and it can be false for the right side.

## My proof
1. Side walk. If the walk over A returns (a, p) then all m entries are pairs, mate i is a natural in 0..n, mark i is 0 or 1, a counts the nonzero mates, p the marks; in kind 1 all mates are 0; in kind 0, mate i = j > 0 implies mate of right j = i. Likewise B with (b, q). A value of the wrong sort gives `none` in Compare, Length or Get, and `none` is neither arm of a later test, so it runs through to the end as `none`, never as a claim.
2. Hence M is given by a bijection between matched left and matched right vertices: no vertex is used twice, a = b. (So the test a = b is implied by the two walks.)
3. Row walk. Every entry of every row is read, each edge (i, j) satisfies: kind 0, mark i = 1 or mark j = 1; kind 1, mark i <= mark j. At the end of row i the mate, if nonzero, was seen as an edge. So M lies in G.
4. Kind 0: the marked vertices C cover all edges and |C| = p + q = a = |M|. Another matching M' picks a marked end at each edge; ends of different edges of M' differ; so |M'| <= |C| = |M|. König's theorem is not used for this. It is used only for completeness: every graph has M, C of equal size.
5. Kind 1: S = marked left, T = marked right, N(S) lies in T, |T| < |S|. A matching covering the left side would send S one to one into T. Contradiction. Completeness: Hall's theorem.

## Special cases
- m = 0 or n = 0: no edge; M empty, cover empty, 0 = 0 + 0, largest: accepted. Kind 1 with m = 0: 0 < 0 fails: refused, right, as the empty matching covers the empty side. n = 0 < m: S = one vertex, T empty: accepted.
- m ≠ n: nothing special. Isolated left vertex i: S = {i}, T empty.
- Vertex used twice: breaks step 2. Mate that is no edge: `rowend`. Mark on both ends: allowed, costs 2; then |C| = |M| can't hold with it if both ends are of the same edge of M (cover would be too large), so only refusals.
- Sparse row with repeated or unsorted entries: `prev < e` refuses. Repetition would not harm truth (the graph would be the same set), order neither: this guard protects the format, not the claim. Entry 0 or > n: refused; without the bound > n the mark lookup gives none.
- Truth is relative to the graph in the input; m and n are bound by the row count and by row length (dense) or entry bound (sparse).
- S empty: 0 < 0 is false, refused, right.

## Guards I will take away, and what I expect
Must be needed for truth: rows binary (e > 1), length of A = m, of B = n, of G = m, of a dense row = n, mark <= 1 (a mark 2 counts twice: helps S in Hall), mate <= m (mate out of range would be a lookup of none, so probably covered by the reciprocal test), reciprocal test, edge test in both kinds, end of row test, |M| = |C|, |T| < |S|.
Expected to be implied by others: a = b; Hall kind has zero mates; mate bound; natural test of m, n (a non-natural m equals no length); `prev < e` (truth), lengths of the inner results; pair lengths (truth).

## My tests and planted faults
All graphs with m, n <= 2 with a full box of certificates, 3x3 with marks and mates in a box, against a brute force largest matching. Planted faults: every guard taken away in the delivered graph must make the search report a false accept or be proved redundant. My evaluator is compared with the reference evaluator; its planted fault: `Compare` equal and greater swapped.
