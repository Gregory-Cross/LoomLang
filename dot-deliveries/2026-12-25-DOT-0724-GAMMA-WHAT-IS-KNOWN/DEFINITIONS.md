# Exact object, with the authors' definitions

SOURCE: Crew, Pechenik, Spirkl (arXiv Jan 5 2023; v3 May 18 2023, §3.1 Definition 3.1, https://arxiv.org/html/2301.02177v3; 2026 journal https://doi.org/10.4153/S0008439526101830). Their description is that the Kromatic generating series “enumerates all colorings of $G$ by nonempty sets of colors”. At adjacent vertices the sets must be disjoint. A proper set coloring κ assigns a finite nonempty subset of positive integer colors to each vertex. For unweighted finite simple undirected G,
\[
\overline X_G(\mathbf x)=\sum_{\kappa}\prod_{v\in V(G)}\prod_{i\in \kappa(v)}x_i.
\]
The series is symmetric, inhomogeneous. The lowest-degree homogeneous part is ordinary chromatic symmetric function X_G, whose each κ(v) is a single color. Weighted generalization exists, but this card is unweighted. Do not confuse Kromatic with Kneser-chromatic (fixed-size sets) or a chromatic polynomial (only finite color count).

SOURCE: Pierson, Power sum expansions for Kromatic symmetric functions using Lyndon heaps, arXiv Feb 28 2025, v3 Oct 1 2025, Corollary 1.6 https://arxiv.org/html/2502.21285v3 and journal https://doi.org/10.1007/s00026-025-00785-8. The corollary states that knowing the KSF is equivalent to knowing the multiset of induced-subgraph independence polynomials. Define I_G(x)=Σ_{S independent}x^{|S|}, including independent empty set; the multiset traverses every labelled vertex subset W⊆V(G), including empty, taking I_{G[W]}(x). Equal coefficients and multiplicities are required, not merely equal value at x=1, total sum, or multiset of graph isomorphism types.

INFERENCE (hand example): take a single edge K2 and limit color variables to x1,x2,x3 (set all others to zero). A used-color set {i,j} has two assignments to the labeled endpoints, whereas {1,2,3} has six assignments because any nonempty proper subset can go to the first endpoint and the complement to the second. Therefore the exact specialization is 2(x1x2+x1x3+x2x3)+6x1x2x3. Its ordinary chromatic symmetric specialization is only the degree-two part. The induced independence multiset of K2 is {1,1+x,1+x,1+2x}. Inclusion-exclusion gives
∏_{i=1}^3(1+2x_i)−2∏_{i=1}^3(1+x_i)+1,
which expands to the same expression. The two singleton subsets contribute separate identical entries. This illustrates why arbitrary finite evaluation cannot prove equality of the entire series. For two isolated vertices the induced full polynomial is 1+2x+x², so even their full independence polynomials distinguish them from an edge.

INFERENCE: [x]I_{G[W]}=|W| and [x²]I_{G[W]}=binom(|W|,2)−|E(G[W])|. Thus the histogram supplies exact per-size edge counts, and in particular the one-vertex-deletion polynomial multiset. These are observables used in the proofs, not arbitrary graph labels. Equality of a chosen scalar computed from that multiset is only a necessary condition for equality of the full KSF.
