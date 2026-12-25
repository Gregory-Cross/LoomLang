# Independent mathematical reader of proofs-reader.md

Scope: Only the supplied proof packet, plus read-only opening of its two cited primary arXiv sources. No census, author verdict, other author files, program execution, or kernel proof consulted. Interpret G throughout as a finite abelian group, as in both primary sources; state that explicitly in the final mathematical claim.

## P1 — sound

For nonzero S, a repeated operand requires a=b, hence sum 2a=0; an output equal to an operand forces the other operand to be zero. A distinct triple containing zero would have to be a+b=0 with a≠b, impossible in exponent dividing 2. Thus adding zero is always valid for distinct-free sets and all distinct facets contain it. Removing zero is inverse to adjoining it and preserves every nonzero one-point extension. In the trivial group the ordinary facet is empty and distinct facet is {0}, so F=D=1.

## P2 — sound, with a short missing detail in the F3² count

For a nonzero element, a≠−a because 2a=0 and 3a=0 together imply a=0. The only possible ordinary-but-not-distinct relation in a nonzero set is a+a=−a. The distinct relations introduced by adjoining zero are exactly opposite pairs together with zero. Consequently adjoining zero is a bijection from ordinary facets to the distinct facets containing zero (check every nonzero addition), and the opposite pair {a,−a} is a valid distinct set which cannot add zero and has a finite maximal extension. Strictness holds in every nontrivial group of exponent dividing 3; trivial group instead gives equality.

For F3², independent a,b have precisely eight nonzero points ±a, ±b, ±(a+b), ±(a−b). Ordinary additions −a and −b fail by repeated operands; a+b fails as a sum; a−b and b−a fail since each added to b or a gives the other existing element. The only other candidate c=−a−b is compatible: all sums of distinct members are negatives of the third, while doubles are own negatives, all absent. Therefore 24 unordered compatible pairs partition into three per triple, giving F=8. Singletons can add any point independent of their direction, and there is no larger ordinary set.

For the distinct facets avoiding zero, the packet's assertion that −b can be added deserves an explicit compatibility argument against *all* existing members. A facet avoiding zero must contain ±a for some a. If it contains no independent b then it is just ±a and any independent b can be added, contradicting maximality. Fix an existing such b. Each of the four outside points a+b, −a+b, a−b, −a−b is excluded already by ±a and b: the first two are sums ±a+b; the last two when added to b equal ±a. Thus the facet is contained in {a,−a,b,−b}. All four together are distinct-free: opposite sums are 0 and independent sums lie outside the set. Maximality forces all four. Each unordered pair of the four one-dimensional directions yields exactly one distinct facet without zero, hence binomial(4,2)=6 and D=8+6=14. This fills the packet's terse inference without changing its count.

## P3 — cited implication verified, scope exact

Balogh–Garcia–Liu–Yang, https://arxiv.org/html/2509.19248v1, Theorem 1.1 explicitly states that some absolute c>10^−64 and integer n0 work for every finite abelian group of even order n>n0 other than the elementary abelian 2-groups, with F≤2^((1/2−c)μ(G)). Its introduction gives μ(G)=n/2 for even order (type I(2)). Theorem 1.6 asserts the distinct asymptotic 2^((1/2+o(1))μ(G)), exceptional family C2^k⊕C3 having 3^((1+o(1))μ(G)/3). Neither asymptotic is necessary here.

The sharper direct citation is Hassler–Treglown, https://arxiv.org/html/2506.17401v1, Proposition 5.3: for any finite abelian group of even order n, D≥2^((n−2)/4). Therefore for even non-elementary-2 G with n>n0 and n≥1/c, F≤2^(n/4−cn/2)≤2^(n/4−1/2)≤D; if n>1/c this is strict. E.g. n>max(n0,1/c) suffices for the strict result, no cutoff for n≤n0 is established. Elementary-2 groups are handled exactly by P1, and no general odd-order claim follows from this argument. Recommend cite Prop. 5.3 directly; no need to invoke the asymptotic exception or estimate its unspecified error, and no numerical universal threshold is supplied by these premises without knowing n0.

## P4 — sound warning

Every ordinary facet extends in the larger hereditary complex, but this relation can fail Hall even when every old facet has an extension. The three vertices/all pair-edges example demonstrates precisely that generic obstruction; it is not a finite-group counterexample.

C4 {1,3} is an ordinary facet: its pair sums are 0 or 2 and both outsiders fail (1+3=0, 1+1=2). Appending 0 introduces three distinct elements satisfying 1+3=0. C5 also verifies the warning and this time both ordinary facets remain distinct facets: from {1,4}, outsiders 0,2,3 make respective triples 1+4=0, 4+2=1, 1+3=4. For {2,3}, use 2+3=0, 1+2=3, 3+4=2. In C5 the ordinary pairs {1,4},{2,3} are the only compatible pairs; the other four pair choices contain a repeated-operand relation. Thus both listed ordinary facets are correct and actually maximal; the example does not refute F≤D.

## P5 — sound

Validity is downward-closed, so one-point tests characterize maximality regardless of edge size; independence uses all forbidden supports, including the singleton {0} in ordinary mode. C3 is a concrete zero control: ordinary facets are {1},{2}; distinct facets are all three two-element subsets of {0,1,2}, since the full set contains 1+2=0 and every pair is distinct-free. Dropping zero from distinct-mode universe would give only {1,2} as a facet and would incorrectly change both the set and count.

## Disposition

No mathematical counterexample to P1–P5 was found. P2 has the small omitted all-existing-members argument supplied above; P3 should directly cite the explicit Proposition 5.3 and retain the unknown large-order threshold. This reads the stated deductions only; it does not prove an injection in arbitrary groups, F≤D for every finite abelian group, any novelty claim, or any finite-census computation.
