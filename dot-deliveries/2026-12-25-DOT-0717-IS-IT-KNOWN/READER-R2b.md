# Blind literature retrieval, reader R2b
Access date: 2026-12-25 UTC (clock read at 07:46:49 UTC). Only assigned rows 31–36. Searches batched in parallel by independent query (not based on another row's answer). Per-row elapsed time not separately stopwatch-timed; conservative wall-clock bound <15 min each, all six searched within a few minutes. No downloaded artifacts, scripts, or external contacts; public web extracts opened, not independent replay of published computational proofs. No unsearched assigned rows.

## 31 — FALSE
Normalization: finite simple undirected graphs; categorical/direct/tensor product, adjacency iff both coordinates adjacent; proper vertex chromatic number. Finite counterexamples already falsify even a broader reading including infinite graphs.
Queries (exact):
- categorical tensor product graphs chromatic number min Hedetniemi conjecture Shitov counterexample latest proof 2026
- Hedetniemi conjecture 2026 latest classical explicit counterexample Zhu 5 chromatic graphs 2025
- Tardif 5 chromatic 4 color product Hedetniemi conjecture counterexample 2023 arxiv
- "The chromatic number of the product of 5-chromatic graphs can be 4" Tardif arxiv
Primary: Shitov, *Counterexamples to Hedetniemi's conjecture*, Annals of Mathematics 190 (2019), pp. 663–667, [paper](https://annals.math.princeton.edu/wp-content/uploads/annals-v190-n2-p06-s.pdf). Opened pp.663,665–666; definition and inequality (H) on p.663 match verbatim mathematical scope. Claim 3 and concluding construction: take finite G of girth ≥6 with fractional chromatic number >3.1, sufficiently large integer q, c=ceil(3.1q), A=G strong-product K_q and B=exponential graph E_c(A). Both A and B are simple finite graphs and both have chromatic number >c; evaluation of a function at the first vertex properly colors A×B with c colors. The paper derives these bounds. Thus strict inequality, not merely disagreement about graph products.
Recent status: opened Zhu's November 2025 survey [article](https://www.sciencedirect.com/science/article/abs/pii/S157401372500070X), corroboration: conjecture fails for every threshold n≥4, holds for n≤3 (threshold n means n-colourability, thus factor chromatic numbers at least n+1). Tardif's 2023 result giving factors of chromatic number 5, product 4, appears in search; DOI https://doi.org/10.1007/s00493-023-00047-2 inaccessible, so not relying on it independently. 2026 search also returned different quantum/Borel variants; those are not needed. A smallest vertex-count explicit adjacency witness was not obtained; Shitov's primary construction is sufficient.

## 32 — KNOWN
Normalization: D_n is number of fixed-point-free permutations of an n-element set, including the unique empty permutation. Standard derangement recurrence.
Queries:
- derangement recurrence d(n)=(n-1)(d(n-1)+d(n-2)) proof bijections
- derangement recurrence 2026 latest proof D_n n-1 D_n-2 combinatorial recurrence 2025 sum rule
Primary modern corroboration: Jean-Christophe Pain, *A Sum Rule for Derangements*, Integers 25 (2025), published 2025-09-17, [paper](https://math.colgate.edu/~integers/z84/z84.pdf#page=6). Opened introduction (defines fixed-point-free permutations), §4 p.6 equation (11), exactly the recurrence. The article uses it as established rather than proving this recurrence anew. Opened [OSU lecture notes](https://people.math.osu.edu/cueto.5/teaching/6501/Au19/files/lecture09.pdf#page=3), course 2019, exact displayed recurrence (ii), n≥2. Recent search found the 2025 primary sum-rule paper and no changed status.
Independent elementary proof: choose j=σ(1)≠1, n−1 choices. If σ(j)=1 remove the two-cycle; what remains is any derangement on n−2 elements. Else remove 1 from its cycle, joining predecessor directly to j; this is a derangement on n−1 elements, and inserting 1 before j is the inverse. So for each j there are D_(n−2)+D_(n−1) choices. Empty and singleton bases are 1 and 0. No ordering or relabelling ambiguity affects the count.

## 33 — NOT FOUND (explicitly open)
Normalization: ∃ odd integer N≥1 with σ(N)=2N, σ sum of all positive divisors, equivalently proper divisor sum N. The integer 1 is not a solution (empty proper sum 0). Odd perfect number existence.
Queries:
- odd perfect number existence open problem 2026 latest proof primary
- odd perfect number Ochem 2026 115 prime factors arxiv existence latest
- odd perfect numbers 2026 latest result exist open Ochem proof arxiv odd sigma N 2N
- 2026 odd perfect numbers "open" "exist" arxiv odd perfect numbers existence 2026
- 2026 odd perfect number nonexistence proof claimed latest arxiv
Opened primary author page https://www.lirmm.fr/~ochem/opn/ : numbered bounds and ongoing computational extensions, including N>10^1500 (published paper) and reported extension N>10^2200; these are conditional on existence, not a witness or full nonexistence proof. The live author page reports stronger factor count than older search snippets, not independently certified here. Opened Ochem and Zelinsky, July 22 2026, [arXiv:2607.19746](https://arxiv.org/abs/2607.19746), §1 Theorem 1: only for exactly one nonspecial even exponent greater than 2, notable prime 3 and exponent ≥23 billion; primary preprint, strictly partial. Opened Mantovanelli July 5 2026 [arXiv:2607.04365](https://arxiv.org/abs/2607.04365), intro and Theorem 1.1: explicitly states problem open, proposes conditional certificate-based exclusion of smallest prime 5,7,11,13,17, leaves 3 and ≥19 outside scope. Certificate not run, not treated as accepted unconditional result. Most recent retrieved December 8 2026 [Wallisch preprint arXiv:2612.17714](https://arxiv.org/abs/2612.17714), abstract concerns primitive nondeficient integers, search extract states existence unknown; opened abstract only, not full proof. Other recent December partial claims surfaced but none establishes existence/nonexistence. No accepted full resolution found. Not FALSE merely because bounded searches or necessary conditions exclude candidates.

## 34 — KNOWN
Normalization: sorting network on 13 wires, fixed comparators, each layer a matching (disjoint pairs), outputs sorted for every input over totally ordered keys. Claim D(13)=9, distinct from size (#comparators).
Queries:
- 13 inputs sorting network optimal depth 9 8 impossible 13 2026
- sorting network optimal depth 13 inputs 9 8 depth lower bound 13 sorting networks table
- sorting network depth 13 2026 Bundala Zavodny optimal depth lower bound 9 Dobbelaere 13 inputs
Primary proof: Bundala, Codish, Cruz-Filipe, Schneider-Kamp and Závodný, *Optimal-depth sorting networks*, JCSS 84 (March 2017) 185–204, [author PDF](https://imada.sdu.dk/~lcf/pubs/paper31.pdf#page=4), [journal](https://www.sciencedirect.com/science/article/pii/S0022000016300836). Opened definitions and Table 1: old upper bound 9 for 13–16, proof explicitly asserts optimality 11–16; p.4 specifically details T(13)≥9 by eliminating all 8-layer possibilities via equivalence reduction and SAT. Lemma 1 zero-one principle: Boolean sorting iff arbitrary input sorting. Table 7 exact n=13 entry d=9 (117 representatives, satisfiable instance 112). This is a published computer-assisted lower bound; no SAT replay here.
Opened exact row 13 of [Dobbelaere table](https://bertdobbelaere.github.io/sorting_networks.html) and exact nine-layer construction [row N13L46D9](https://bertdobbelaere.github.io/sorting_networks.html#N13L46D9), 46 compare/exchange elements; min depth column 9, cites BZ14. Nine explicit disjoint-pair layers supplied there, no local test run. The separate 45-comparator construction has ten layers, so not confused with depth.
Current-status: [Leaps in Bounds D(13)](https://leapsinbounds.org/constants/sorting-network-depth-13/), corroboration, opened; 2026-11-11 upper bound certificate linked (not downloaded), 2026-11-22 retrieved author table, 2013/2014 lower bound recorded. No newer result changes exact depth. Author table opened live on access date; no independent verification of the certificate.

## 35 — FALSE
Normalization: converse of Fermat little theorem with universal quantifier over *all* integers a, not merely units: a^n≡a (mod n) ⇒ n prime, n>1.
Queries:
- Carmichael numbers 561 a^n congruent a mod n all integers Fermat converse 2026 proof
- Carmichael numbers latest 2026 Korselt criterion 561 smallest proof all integers research
- Carmichael 1910 note new number theory function 561 Carmichael original paper 1910 PDF
Opened Halbeisen and Hungerbühler, [On generalized Carmichael numbers](https://www.math.ch/norbert.hungerbuehler/publications/carmichael/carmichael.pdf#page=2), p.2 discussion of equation (1), exact all-integer congruence and 561 counterexample from Carmichael 1910, Korselt criterion. Opened recent primary [Integers 26 (2026) AA102](https://math.colgate.edu/~integers/aa102/aa102.pdf#page=2), p.2 definition, exact all-base equivalence and smallest Carmichael number 561, criterion (2). It is primary research on generalizations and corroboration for established witness, not original 1910 discovery. Original 1910 paper surfaced in search but not inspected.
Independent direct counterexample: 561=3·11·17, composite. For each p=3,11,17, if p|a then a^561≡a≡0 mod p; otherwise p−1∈{2,10,16} divides 560, so Fermat gives a^560≡1 mod p. Thus all three primes divide a^561−a for every integer a, including nonunits and negatives, and since the primes are distinct their product 561 divides it. Recent source states minimality (not independently exhaustively checked).

## 36 — KNOWN
Normalization: indexed finite family (S_1,…,S_n) of finite sets, injective choice function f:[n]→union with f(i)∈S_i, iff for J⊆[n], |⋃_(j∈J)S_j|≥|J|. Hall's marriage theorem / system of distinct representatives.
Queries:
- Hall marriage theorem distinct representatives finite sets union k 1935 primary paper 2026 proof
- Hall 1935 On representatives of subsets pdf Philip Hall theorem
- Hall marriage theorem latest 2026 proof formalization 2025 Cameron finite system distinct representatives
Primary original: Philip Hall (1935), *On Representatives of Subsets*, JLMS 10, 26–30, DOI https://doi.org/10.1112/jlms/s1-10.37.26. Opened [original scan mirror](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2), p.27 Theorem 1 and preceding necessity argument; proof pp.27–29. Distinction is formally distinct list positions, not necessarily different actual sets. Thus repeated sets are included; empty set fails singleton condition, n=0 vacuous.
Current-status corroboration: Peter J. Cameron, *Hall's marriage theorem*, JLMS 113 (2026), first published Jan 6 2026, [full text](https://londmathsoc.onlinelibrary.wiley.com/doi/full/10.1112/jlms.70378), opened Theorem 1.1 and accompanying proof. It states exactly necessary and sufficient conditions on indexed tuple, including k=0; discusses stronger results in later sections. Finite case is old established theorem, not a current open generalization.

Unsearched rows within this assignment: none. Rows 25–30 were not assigned and not searched.
