# Reader R1A — blind literature retrieval, assigned 01–08
Checked 2026-12-25 UTC. Actual public web searches, each topic queried independently, some dispatched in batches. The row timings below are observed UTC start/end of the final individual confirmation search (not the total review time; initial search and page reading durations were not individually measured). All eight assigned rows received substantive searches and source checks. Earlier searches and opens returned quickly, with batch tool durations 0.4, 0.5, 0.4, 2.2, 5.2, 0.4 and 0.4 seconds; no statement approached the 15-minute cap. No key, other packets or repository read; no files downloaded; no contacted party. Proofs and formal certificates were not independently rerun.

| ID | Outcome | Source, exact location and match | Confirmation search UTC |
|---|---|---|---|
| 01 | KNOWN | Robertson, Sanders, Seymour & Thomas, *The Four-Colour Theorem*, JCTB 70 (1997), 2–44, [abstract](https://www.sciencedirect.com/science/article/pii/S0095895697917500), states and supplies a second computer-assisted proof for loopless planar graphs. Simple planar graphs are a subclass; assigning four labels is precisely proper vertex colouring. | 07:43:16.868–17.208 (340 ms) |
| 02 | NOT FOUND — explicitly open | Chamberland & Straub, *Weakening the Legendre Conjecture*, [§1, Conjecture 1.1 and following paragraph](https://arminstraub.com/downloads/pub/legendre-riemann.pdf#page=1), states exactly the prime-between-squares problem and confirms it remains without proof. Theorem 1.2 assumes RH and concerns strictly larger powers, not squares. Sorenson & Webster, [*An algorithm and computation to verify Legendre's conjecture up to 7·10^13*, 2025, abstract](https://link.springer.com/article/10.1007/s40993-024-00589-4) is a finite verification, not a theorem for every integer. The final search surfaced a recent preprint reporting further finite checks up to 10^14 and powers 11/5, likewise not square universality; these newer claims not independently checked. | 07:43:17.208–17.518 (310 ms) |
| 03 | FALSE | Alexeev & Mixon, *Forbidden Sidon subsets of perfect difference sets, featuring a human-assisted proof*, [§1 Definition 1, Conjecture 7, counterexample; §3 direct proof](https://arxiv.org/abs/2510.19804), proves that A={1,2,4,8,13} cannot extend to any finite perfect difference set modulo any positive v. Their Sidon definition is exactly nonzero ordered differences distinct. Independently by inspection, the ten positive differences are 1,3,7,12,2,6,11,4,9,5 (distinct); negatives also distinct. They also rediscover Hall's prior counterexample {-8,-6,0,1,4} (Theorem 24). A cyclic perfect difference set of k distinct residues has v=k(k−1)+1; this is the target setting. If zero differences modulo v were allowed for two distinct integers of the enlarged set, there would be too few nonzero ordered differences to cover all v−1 residues, so the statement also mandates distinct residues. Published PNAS 123(21) 2026, DOI 10.1073/pnas.2531760123, [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/42172271/). | 07:43:17.518–17.857 (339 ms) |
| 04 | KNOWN | Lam, Thiel & Swiercz, *The Non-Existence of Finite Projective Planes of Order 10*, [Canadian J. Mathematics (1989), extract](https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/nonexistence-of-finite-projective-planes-of-order-10/EBD5E851090B1983978BBC6FE18D2A3F), defines the plane's incidence axioms. Bright et al., *A SAT-based Resolution of Lam's Problem*, [§1 and §6 Conclusion](https://arxiv.org/abs/2012.04715), independently resolve the remaining search, following earlier SAT subcases, with checkable nonexistence certificates (not a fully formal proof; encoding and theoretical reductions still trusted). Scope bridge: rows are lines and columns points, all sizes 11. Two columns cannot share two rows, since those rows would intersect twice. The 111 rows each account for 55 pairs of points, totalling 6105 = choose(111,2), hence all pairs of distinct points lie on exactly one line. This is a projective plane of order 10. Its nonexistence proves the statement. | 07:43:17.857–18.178 (321 ms) |
| 05 | KNOWN | *Counting spanning trees in a complete bipartite graph which contain a given spanning forest*, [§1, Theorem 4, equation (1); §5 proof](https://arxiv.org/abs/2103.05294). The intro explicitly gives the known formula and credits Fiedler–Sedláček (1958). Theorem 4 proves a stronger spanning-forest containment formula; choose the spanning forest consisting exclusively of a+b singleton vertices. Each singleton on the a-side contributes b, each on the b-side contributes a; cross term vanishes. Divide b^a a^b by ab, obtaining a^(b−1)b^(a−1). Statement's connected acyclic edge subsets with a+b−1 edges necessarily span all vertices, and are exactly these trees. | 07:43:18.178–18.484 (306 ms) |
| 06 | NOT FOUND — explicitly open | *On the existence of factors intersecting sets of cycles in regular graphs*, European J. Combinatorics 135 (May 2026), 104366, [§1, Conjecture 1.1 and following paragraph](https://lirias.kuleuven.be/retrieve/ea844fd9-1177-4396-a12d-ff6bd64d2e8e#page=2), states Berge–Fulkerson exactly; records verification for cubic graphs up to 36 vertices and expressly says general solution still distant. A three-neighbour graph is cubic, no essential edge means bridgeless, and each edge list is a perfect matching. The lists may repeat; this matches the standard conjecture. Disconnected case equivalent by componentwise assembly. | 07:43:18.484–18.778 (294 ms) |
| 07 | FALSE | Odlyzko & te Riele, *Disproof of the Mertens conjecture*, [§1, eq. (1.1), printed p.139](https://ir.cwi.nl/pub/1823/1823D.pdf#page=2), 1985. Their M(x) is the sum in the question: Möbius function equals (-1)^k on squarefree positive n, including 1 with k=0, otherwise zero. They prove limsup M(x)/sqrt(x)>1.06 and liminf<-1.009, stronger than needed to contradict the non-strict bound in the statement. Their disproof is existential and supplies no particular x; that is still decisive. | 07:43:18.778–19.116 (338 ms) |
| 08 | KNOWN | McGuire, Tugemann & Civario, *There is no 16-Clue Sudoku: Solving the Sudoku Minimum Number of Clues Problem via Hitting Set Enumeration*, [abstract, §1 and §1.1, §8](https://arxiv.org/abs/1201.0749). Defines exactly 9x9, rows, columns and 3x3 blocks, unique completion; exhaustive computer-assisted proof excludes every 16-clue puzzle, establishing minimum 17. | 07:43:19.116–19.414 (298 ms) |

## Exact query log (initial, follow-up, final confirmation)

01
- four color theorem planar graph theorem Appel Haken proof
- Robertson Sanders Seymour Thomas four colour theorem graph planar proof 1997

02
- Legendre conjecture prime between consecutive squares open
- Legendre conjecture remains open primes consecutive squares Sorenson Webster 2025 arxiv
- Legendre primes consecutive squares conjecture open 2026 paper integer

03
- Sidon set extension perfect difference set finite integers conjecture
- Forbidden Sidon subsets perfect difference sets Hall counterexample 2025
- Alexeev Mixon Forbidden Sidon subsets perfect difference sets counterexample 1 2 4 8 13

04
- projective plane order 10 nonexistence 111 Lam theorem
- Lam Thiel Swiercz 1989 projective plane order 10 proof final SAT Bright 2021
- Bright SAT based resolution of Lam problem nonexistence projective plane order ten

05
- complete bipartite graph number spanning trees a b matrix tree theorem proof
- spanning trees complete bipartite graph formula a b theorem enumeration proof
- complete bipartite spanning trees m n formula bipartite Prüfer code theorem arxiv
- Fiedler Sedlacek 1958 complete bipartite graph spanning trees m n formula

06
- Berge Fulkerson conjecture six perfect matchings bridgeless cubic graph open
- Berge Fulkerson conjecture 2026 open regular graph factors Zamfirescu
- Fulkerson six perfect matchings bridgeless cubic graphs conjecture 2026

07
- Mertens conjecture disproved Odlyzko te Riele square root Mertens function
- Disproof Mertens conjecture Odlyzko te Riele limsup 1.06
- Odlyzko te Riele disproof Mertens conjecture 1.06

08
- minimum sudoku clue problem no 16 clue Sudoku McGuire Tugemann Civario
- McGuire Tugemann Civario no 16 clue sudoku proof unique completion

## Access limitations
02: direct publisher open failed; author-hosted PDF and Springer paper readable. 03: PMC open encountered CAPTCHA; original arXiv source and PubMed published abstract readable in returned search. 04: original publisher provides extract, not full HTML; SAT paper's open preprint and final conclusion readable. 05: Wiley open failed; research preprint with complete stronger theorem readable. No assigned statement unsearched. IDs 09–24 were outside assignment and not searched. Distinguish source-supported open status from proof of unprovability: neither 02 nor 06 claims impossibility of proof or absence of all newer results.
