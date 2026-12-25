# Round 2 blind retrieval — statements 25–30

Access date: 2026-12-25 UTC (command returned 07:46:34 when writing this report). Search calls batched across independently normalized rows; individual stopwatch not recorded. Conservative elapsed bound <15 minutes per row; all were completed in one brief retrieval pass. The open results were read in the web search interface; no files downloaded. No key consulted. All six assigned rows searched; 31–36 not assigned or searched.

## 25 — KNOWN
Normalization: count all independent vertex subsets of the chordless undirected cycle C_n, including empty set. Positions are fixed; do not quotient by cyclic rotation or reflection. The wraparound edge closes the cycle. For n≥3 it is a simple graph.
Queries:
- independent sets cycle graph Lucas number L(n) counting proof Fibonacci cycle graph
- Lucas number independent sets cycle graph 2026 latest proof
- independent sets cycle Lucas number 2025 2026 graph Fibonacci Lucas cycles
- Prodinger Tichy Fibonacci numbers of graphs independent sets cycle original paper

Direct source opened: James Alexander and Paul Hearding, A Graph-Theoretic Encoding of Lucas Sequences, Fibonacci Quarterly 53 (Aug 2015), p.237, Theorem 1.1 equation (1.2), plus Theorem 1.2 and Section 2 (primary generalization). https://www.fq.math.ca/Papers1/53-3/AlexHeard01232015.pdf . It uses the given initial Lucas values, counts independent sets of every cardinality, and takes C_n as the cycle. Theorem 1.2 specializes at a=b=1. Different conventions for n=1,2 are outside the claim. Independent proof: partition sets by occupancy of vertex 0; excluded gives path on n−1 vertices, included leaves path on n−3. Their counts are F_(n+1) and F_(n−1) respectively, since path counts satisfy the Fibonacci recurrence with empty path count 1. Sum equals L_n by recurrence and starting values. E.g. n=3 gives 4. Current-status check: queries returned 2024 online version of 2015 article and original Prodinger–Tichy (1982) metadata; OEIS 2026 listing corroborates, but not relied on for proof. No later correction found.

## 26 — NOT FOUND (explicit open)
Normalization: Kelly–Ulam graph reconstruction conjecture: D(G)=D(H) as multisets of isomorphism classes of induced, unlabelled vertex-deleted graphs (all n cards, duplicates retained), for finite simple undirected graphs of order n≥3, implies G≅H. Not edge reconstruction or directed reconstruction.
Queries:
- graph reconstruction conjecture vertex deleted deck 2026 latest proof counterexample simple graphs
- graph reconstruction conjecture 2026 arxiv vertex reconstruction conjecture remains open proof
- site:arxiv.org "reconstruction conjecture" "2026" graph vertex deck
- graph reconstruction conjecture latest December 2026 proof counterexample vertex deck reconstruction

Opened: J. Antony Aravind and S. Monikandan, A Reduction of the Reconstruction Conjecture using Domination and Vertex Pair Parameters, Jan 2 2026, https://arxiv.org/abs/2601.00620 , abstract and §1. Defines cards and deck, and establishes a reduction to certain 2-connected graphs with domination number 2 or both G and complement of diameter 2. A reduction is not the required proof. Directed counterexamples noted in §1 are out of scope.
Current-status corroboration: Emilie Dufresne et al., Shuffling the Deck: Invariant Theory and the Graph Reconstruction Conjecture, Apr 17 2026, https://arxiv.org/abs/2604.16567 (opened abstract), surveys precisely the conjecture and presents an invariant-theoretic approach, not a full resolution. Latest-date query returned descriptions still identifying it as conjecture (not relied on as primary evidence). No established general resolution found.

## 27 — FALSE
Normalization: Does ordinary adjacency cospectrality (equality of characteristic polynomials with multiplicities) imply isomorphism for every finite simple graph?
Queries:
- cospectral nonisomorphic graphs adjacency matrix K1,4 C4 isolated vertex characteristic polynomial
- cospectral graphs adjacency nonisomorphic counterexample 2026 latest

Opened direct witness: How to Distinguish Cospectral Graphs (2022), Mathematics 10(24), 4802, introduction and Figs 1,2, https://www.mdpi.com/2227-7390/10/24/4802 . Both are undirected simple graphs; paper states minimum order 5 and explicit polynomial in det(A−λI) convention. Witness on vertices 1..5: G edges 12,13,14,15; H edges 12,23,34,41. G is connected and H is not. Spectra both {2,−2,0,0,0}; the star has rank 2 and eigenvalues ±√4, while C4 has eigenvalues ±2,0,0 and isolated vertex adds 0. Thus monic characteristic polynomial λ^5−4λ^3 exactly, no relabelling can make graphs equal. Current-status direct source opened: Irregular Cospectral Graphs with Distinct Lovász Numbers (2026), https://www.mdpi.com/2227-7390/14/22/4125 , abstract, provides much stronger counterexample families, connected irregular pairs with equality of five spectra; corroborates but is unnecessary for the five-vertex disproof.

## 28 — KNOWN
Normalization: Euler's partition identity p_distinct(n)=p_odd(n) for n≥1, unordered multisets of positive integer parts. Distinct parts means no repetitions; odd parts may repeat, no zero/negative parts.
Queries:
- Euler partition theorem distinct parts odd parts bijection proof generating function
- Euler partition theorem odd distinct parts 2026 latest proof

Opened source/current check: George E. Andrews, Rahul Kumar, Ae Ja Yee, On Euler's partition theorem, published online Dec 11 2025, 2026 issue, https://www.aimsciences.org/article/doi/10.3934/fcnt.2026003?viewType=HTML , abstract equation A(n)=B(n)=C(n+1)=D(n+1)/2. Primary paper extends the classical identity; same n>0, same two classes. Corroboration from Andrews and Eriksson, Integer Partitions, Chapter 2 (2004), search result gives bijection, and paper's references identify Glaisher (1883), not independently opened. Direct proof: for each odd a, express multiplicity m_a in binary, and replace by distinct parts 2^j a for its set bits. Inverse factor each distinct part uniquely into odd factor and power of 2, producing that many copies of the odd factor. Preserves total and is bijection. This settles every positive n, not only samples.

## 29 — KNOWN
Normalization: fixed labelled vertex set [n], simple undirected unrooted trees, n≥2; connected acyclic implies n−1 edges. Labels are not forgotten. Cayley's formula n^(n−2).
Queries:
- Cayley formula labeled trees n^(n-2) proof Cayley 1889 Prufer sequence
- Cayley formula labeled trees 2026 latest proof Prüfer codes

Opened: Alok Bhushan Shukla, A short proof of Cayley's tree formula, https://arxiv.org/abs/0908.2324 (arXiv metadata dated Aug 17 2009; rendered body says March 22 2026, so metadata discrepancy not resolved). Theorem and proof identify fixed vertex set and n−1 edge count and derive the recurrence by counting trees containing a specified edge, followed by Lagrange inversion. Current status: Laurent Bartholdi and Persi Diaconis, An algorithm for uniform generation of unlabeled (Pólya) trees, online May 14 2026, https://www.cambridge.org/core/journals/forum-of-mathematics-sigma/article/an-algorithm-for-uniform-generation-of-unlabeled-polya-trees/9D942C456A07CC42344DBDF0E78A57B8 , §2.2 (search excerpt) and §3.1 (opened), extends Prüfer coding. Root fixed at vertex 1, so this count is also the unrooted labelled count. Direct proof by Prüfer code: remove the least labelled leaf, record its neighbour, repeat n−2 times. Invert by attaching the least remaining label absent from the remaining word to its first entry, then deleting the attached label and first entry; finish with the last edge. Hence exactly n choices in each of n−2 positions, with n=2 giving the empty word and unique edge.

## 30 — NOT FOUND (explicit open)
Normalization: Landau's fourth problem, infinitely many prime values of P(z)=z²+1 with z∈Z_{>0}. Equivalently infinitely many primes of this form (distinct z gives distinct P(z)). P is irreducible and has no fixed prime divisor (P(1)=2, P(2)=5). Not a statement about prime factors, semiprimes, or averaging over shifts.
Queries:
- Landau fourth problem infinitely many primes n squared plus one 2026 latest proof counterexample primary paper
- site:arxiv.org "n^2+1" primes 2026 Landau open
- "primes of the form" "n² + 1" "open" 2026 number theory arxiv
- Landau problem primes n^2+1 2026 arxiv prime factors quadratic polynomial open problem
- Grimmelt Merikoski Pandey Pascadi October 2026 primes quadratic polynomials almost all shifts arxiv

Primary recent preprints opened:
- Lasse Grimmelt and Jori Merikoski, On the greatest prime factor and uniform equidistribution of quadratic polynomials, May 1 2025, https://arxiv.org/abs/2505.00493 , abstract: greatest prime factor ≥n^1.312 infinitely often, not enough for number itself to be prime.
- Lasse Grimmelt, Jori Merikoski, Mayank Pandey, Alexandru Pascadi, Primes and the Möbius function over quadratic polynomials, Oct 30 2026, https://arxiv.org/abs/2610.41356 , abstract and §1 introduction: explicitly identifies quadratic prime-value question as open and gives asymptotics for almost all h in growing ranges, not each fixed h, so cannot specialize to h=1. Extractor omitted some display equations; scope and exception quantifier visible.
- Andrei Fedotkin, On the Infinitude of Primes of the Form n^2+1: A Complete Solution to Landau's Fourth Problem, author uploaded May 12 2026, https://www.researchgate.net/publication/404774770_On_the_Infinitude_of_Primes_of_the_Form_n2_1_A_Complete_Solution_to_Landau%27s_Fourth_Problem , opened author manuscript, Lemma 3.1 and Theorem 3.2. Claim only, not accepted resolution: Lemma 3.1 bounds primes with representation x²+y², x>y≥2 by √X because each prime has unique pair, but that does not imply x alone is unique across primes. Concrete obstruction: 41=5²+4² and 29=5²+2², both prime, same x. The counting proof's injection is invalid. Thus does not settle the target. No established proof or disproof retrieved.

Summary: 25 KNOWN; 26 NOT FOUND (explicit open); 27 FALSE; 28 KNOWN; 29 KNOWN; 30 NOT FOUND (explicit open). All outcomes based on searches and exact scope checks above; no exhaustive proof of absence is claimed.
