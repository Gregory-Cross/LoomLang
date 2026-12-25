# Hand certificate: f=x⁴−10x²+1

The claimed no-factor result is over Q, monic integer f. Set A=10, H=(A+2)^2=144. For any factor of degree≤2, the coefficient bound is valid: roots of f have absolute value≤A+1=11 (Cauchy), and a monic factor of degree k≤2 has each coefficient bounded by (1+11)^k≤144 (Vieta).

Take p=5 (prime) and M=5⁴=625>288. Mod 5, f=(x²+2)(x²+3). Both quadratics are irreducible: the squares mod5 are 0,1,4 so neither −2 nor −3 is a square. They are distinct and coprime. The lifted monic factors modulo625 are

    h₁=x²+402,     h₂=x²+213.

Their product has x² coefficient 615≡−10 (mod625); constant 402·213=85626=137·625+1. They reduce to the two distinct factors mod5. By uniqueness of coprime monic Hensel lifting, any monic integer factor of f of degree ≤2 must be congruent mod625 to one of these two factors (a linear factor cannot reduce to a union of degree-two irreducibles). As M>2H, centered coefficients in [−312,312] are the only possible coefficients of a degree≤2 factor satisfying the bound. But constants of h₁,h₂ center to −223 and +213; both have absolute value>144. Thus neither can be a true factor. No factor of degree≤2, hence none of positive proper degree (take the smaller factor; Gauss's lemma).

For clarity: the certificate checks p primality, M power and bound, irreducibility and distinctness mod p, exact product mod M, and both possible smaller-degree groupings. Hensel uniqueness and the coefficient bound justify the coverage. This is a mathematical certificate, not evidence that a particular program ran.
