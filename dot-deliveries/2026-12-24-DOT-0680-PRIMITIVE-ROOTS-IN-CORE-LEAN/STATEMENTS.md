# 0680 proof roadmap (frozen before runs)

All statements concern exact PrimeNat p, natural modular arithmetic, no application outside mathematical primitive roots and program08 certificate theorem. Core-only.

Road A (count orders): prove nonzero residues form a group; each order divides p−1; root-count bound for x^d=1; classify number of elements of each order, show count equals Euler totient divisor counts by induction, then existence of order p−1. Roughly 8 major packages, including totient-sum and exact count argument. More work because counting elements of *exact* order.

Road B (chosen): prove cancellation/nonzero multiplication of nonzero residues; obtain positive order for any nonzero residue and division criterion; infer order≤p−1 from distinct powers. Prove Fermat (or order divides p−1 via cosets or permutation). Use root count to choose for each q|p−1 an element not annihilated by exponent (p−1)/q. Extract element of order q^k when q^k exactly divides p−1, using order-of-power or divisibility. Combine commuting elements of pairwise coprime orders, finish product=p−1 by grouped factor list. Roughly 7 main packages, no exact count of orders or totient. Root existence is exactly Primitive679; apply prime_complete679 (conditional theorem from 0679, actual E3 Returns).

Counting: 0679 proved abstract CountTree/CountForest arithmetic I≤L,2^L≤p and node bound2(b−1) on relations. Tie to actual Good tree by a structural certificate-entries relation (leaf occurrence, child row occurrence, ordered row suffix, tally). Show each internal odd prime has direct child2, product of other child primes times2 ≤p (distinct prime powers). This is distinct from merely measuring a sample.

Targets not yet established: exact finite-field polynomial root-count theorem; modular order/prime-power extraction/combination; unconditional primitive root; actual Good size relation. Report exact closures and remaining hypotheses. No schema/solver/cryptographic applications, no external libraries or native execution.
