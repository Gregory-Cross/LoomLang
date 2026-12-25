# 1. A stronger separating polynomial

**INFERENCE.** The previous card's monic quadratic x²+44100 is irreducible over Q (it has no real root). For the shelf's primes 2,3,5,7, it reduces to x², hence allows degree 1 for every modular factor-degree list. Unshifted Eisenstein fails because each p² divides 44100. At shift 1, the coefficient of x is 2 and the constant 44101 is odd, so no allowed p works. This is a failure of both finite menus, not a defect in their validity.

A smaller-coefficient and *stronger* counterexample is f=x⁴−10x²+1. It defeats the degree-intersection idea even with every prime, and Eisenstein even with every integer shift.

- Irreducible: Gauss's lemma reduces rational factorization of this monic integer polynomial to monic integer factors. A linear factor has rational root ±1 (constant 1); f(±1)=−8. A quadratic factorization must be (x²+ax+b)(x²−ax+d), with bd=1 and b,d both +1 or both −1. Comparing x² gives a²=12 or 8, impossible. Thus irreducible.
- Shifted Eisenstein: for f(x+t) the x³ coefficient is 4t. For an odd prime p, divisibility of this coefficient implies p|t, so the constant f(t)≡1 mod p, impossible. For p=2, if t even the constant is odd; if t odd, f(t)≡1−2+1=0 mod4, so Eisenstein fails the strict p² requirement.
- Degree sieve: for every odd prime p the polynomial's four roots (with multiplicities) in F_(p²) are ±sqrt(2) ±sqrt(3), since any element of F_p has a square root in F_(p²) (including zero). Hence every irreducible factor modulo p has degree 1 or 2. At p=2 it is (x+1)^4. Degree 2 is always a possible subproduct degree, so no intersection over primes excludes 2. This includes bad primes and repeated factors, as required.

The usual x⁴+1 also defeats all modular degree sieves (odd primes have order at most2 modulo8, all roots in F_(p²)), but x⁴+1 shifted by 1 is Eisenstein at 2. The stronger polynomial avoids that escape. The quartic is not part of the frozen quadratic native panel; its proof here is mathematical.

# 2. Complete evidence and tradeoffs

**SOURCE:** examples/12-irreducible-polynomial/README.md: the existing monic input allows primes 2,3,5,7 and shifts 0,1; modular factor certificates use only degrees up to6 and some right certificates already exceed its record limit. Its two mechanisms are useful sufficient tests; neither is complete.

**INFERENCE.** We speak of positive-degree monic integer f, and reducibility into two positive-degree rational factors. Primitive nonmonic extension below. Integer-ring irreducibility where nonunit constant factors count first needs content handling.

| Method | Existence for every irreducible? | Evidence and check |
| --- | --- | --- |
| Any single prime irreducibility; finite or arbitrary-prime degree intersections | No; the quartic above works even with all primes | Efficient when a suitable prime gives a short modular factorization; degree subset intersection. More primes cannot break a Galois-cycle obstruction. |
| Shifted Eisenstein (even arbitrary shift/prime) | No; stronger quartic above | Tiny prime/shift plus divisibility checks. Keep it. |
| Bound coefficients and try every possible smaller integral factor | Yes; Gauss + root bound/Vieta | For each monic candidate of degree≤floor(n/2), exact polynomial division with nonzero remainder. Certificate table may have sum_{k=1}^{floor(n/2)}(2H+1)^k rows; each remainder length <k, or quotient/remainder plus check. A checker can recompute division and merely require all candidates covered. |
| Single sufficiently large integer evaluation of every bounded candidate (chosen general method) | Yes; exact polynomial division remainder separation below | Same candidate count, but only natural quotient/remainder arithmetic per row; no polynomial long division within the checker. Larger numbers, possibly slower than direct division. |
| Kronecker interpolation at several integer points, nonzero values | Yes; Gauss plus finite divisors and interpolation | Choose k+1 distinct integers where f nonzero for each smaller-factor degree k. For every possible signed divisor tuple of f(t_i), interpolate unique degree≤k rational polynomial, reject noninteger/nonmonic/degree mismatch or nondividing candidate. Certify complete divisor lists of each evaluation (e.g. checked integer prime factorization), all Cartesian combinations. Product of divisor counts could be huge, but often drastically smaller than uniform coefficient grids. |
| Modular factor lifting, with coefficient bound and recombination | Yes for primitive square-free irreducibles in characteristic zero, with suitable prime and complete lifting | Choose prime not dividing leading coefficient/discriminant; factor mod p; lift all coprime factors modulo p^a sufficiently large to reconstruct bounded coefficients; enumerate subset products, reconstruct candidates, perform exact polynomial division. Completeness requires certified factorization, Hensel lifting and subset coverage (including potential degenerate cases). Practical CAS prefer sophisticated recombination; not a tiny core proof. |
| Quadratic discriminant bracket | Yes on monic quadratics, not general | Negative discriminant, or one integer r bracketing two consecutive integer squares strictly. Constant number exact comparisons/products. For large c and n=2 this beats uniform coefficient enumeration by orders of magnitude. |

No universal shortest checker is known from these comparisons. The one-point grid check has the simplest general arithmetic inner loop; it trades size and large numerical width for easy traceable obligations. On small degree2 the discriminant method is unequivocally preferable. The general exhaustive method stands beside the quick tests as a fallback mathematical certificate, not a replacement or a runtime claim.

# 3. A finite certificate using one sufficiently large evaluation point

Let n=deg f≥2, A=max(1,max |f_i|), R=A+1. Cauchy's root bound gives |z|≤R for complex roots of monic f: for |z|>1+A, |z|^n>A sum_{i<n}|z|^i. A monic factor's roots are a submultiset of f's roots. By Vieta its coefficients are bounded by (1+R)^k≤H=(A+2)^n. Any reducible monic f has by Gauss's lemma a monic integral proper factor of degree 1≤k≤floor(n/2); thus the grid covers it.

For a candidate q monic degree k, all lower coefficients between −H and H, divide f=q s+r by monic polynomial long division over Z. At each elimination the current coefficient max grows by at most a factor H+1: subtract the leading coefficient times shifted q. At most n−k+1≤n steps. Hence every remainder coefficient has magnitude ≤D=A(H+1)^n. Let B=2D+2H+3. For nonzero r with degree j<k, its leading coefficient is a nonzero integer and

    0 < B^j − D sum_{i<j} B^i ≤ |r(B)|
    |r(B)| ≤ D sum_{i<k} B^i < B^k/2 < B^k − H sum_{i<k} B^i ≤ q(B).

This uses B−1>2D,2H. Thus q(B)>0 and q(B) divides f(B) **iff r=0**: no accidental point divisibility from a nonzero polynomial remainder. Monicity and B sufficiently large also give f(B)>0. This is why a single evaluation alone, without the remainder bound, would not prove completeness.

Certificate: fix B and H by the formulas rather than trusting producer values. For each candidate q in increasing degree, lexicographic lower coefficients from −H to H (exactly (2H+1)^k, including duplicate value cases if any), give Q≥0 and an integer remainder 0<r0<q(B) with f(B)=q(B) Q+r0. A checker computes candidate evaluation by Horner and f(B) once, verifies exact product/sum and inequalities for every table row in fixed order, plus exact row count. A reducible f has a divisor candidate, so no valid positive remainder row exists (soundness). An irreducible f has every candidate nondividing; the natural Euclidean quotients/remainders at B give all required rows (completeness). Degree1 is vacuous; degree0 outside question. There is no requirement to list a factor candidate provided by an untrusted producer without verifying coverage.

Let F=sum_{1≤k≤floor(n/2)}(2H+1)^k. The certificate has F rows, two natural values each. Q,r0 have O(n log B) bits. Checker uses O(F n) arithmetic operations with straightforward Horner per row, or amortized recurrence for candidate values; bit work depends on multiplication and division (or comparison) of O(n log B)-bit numbers. This is a format-specific enumeration bound, not a lower bound on all possible proof systems. Could use direct nonzero polynomial remainders instead, reducing number widths at cost of more arithmetic. No universal speed ranking asserted.

Primitive nonmonic extension (paper): for leading coefficient L>0 and coefficient bound A≥max(L,|f_i|,1), positive leading of integral factor is a divisor of L by Gauss; enumerate l|L and lower coefficients bounded H=L(A+2)^n. Pseudo-division gives l^(n−k+1)f=q s+r with integral s,r, deg r<k, each elimination scales by l and subtracts lead times q, so D=A(L+H)^(n+1) suffices. Choose B=2D+2H+3. Same separation compares |r(B)|<q(B), checking nondivisibility of l^(n−k+1)f(B). Exact rational divisibility iff r=0 because l>0. Normalize negative leading sign first. This extends the paper argument to primitive nonmonic input without pretending the monic checker covers it; nontrivial content is separate if irreducibility in Z[X] allows degree-zero nonunit factors.

The existence rests on classical Gauss's lemma, Cauchy root bound, Vieta/fundamental theorem of algebra and elementary division. A complete algorithm is not automatically a small proof. The actual checked path in this card is reported separately; this general construction is paper only if its Loom implementation is not present.
