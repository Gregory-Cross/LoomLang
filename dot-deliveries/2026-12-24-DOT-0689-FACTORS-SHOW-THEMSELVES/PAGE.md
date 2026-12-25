# Why a true factor cannot hide

Take a monic integer polynomial F and a verified list of distinct monic irreducible factors modulo a prime p, lifted to modulus M=p^a. Any genuine proper factorization splits the list at p. Bounded-degree uniqueness forces the same split at M. If M>2H, a true factor with coefficients in [-H,H] is exactly the centered subgroup. The real checker enumerates covered small-degree groups, so if it returns yes, such a group must not divide F at the chosen integer evaluation point. But a genuine polynomial factor necessarily does divide at that point. Contradiction.

**Standing:** conditional source theorem kernel-checked, including the product reduction, subgroup lifting conditional on field facts, centering, exact source evaluation and refusal. Exact original H bound and actual divisor-trial/distinctness to finite-field prime/Bézout properties remain open in core Lean. No unconditional claim and no new native runs.

## Irreducible example, no real roots
F=x²+1. F(x)>0 on the real line. Degree two, so no rational linear root and hence irreducible over Q. A=1, H=3, choose p=5,a=2,M=25>6; T=1876. Modulo 5, factors x+2,x+3; their lifted residues x+7,x+18 multiply to x²+25x+126, congruent x²+1 mod25. Centered constants +7,-7 exceed H; no possible bounded integer linear factor appears. These are hand calculations, not a native run.

## Reducible example
F=x²−1=(x−1)(x+1). Same A,H,M,T. Lifted subgroup x+24 centers to x−1, and x+1 stays x+1. B=2·1·4²+2·3+3=41, N=1680. The subgroup values 40 and 42 divide 1680 exactly. Thus the soundness argument predicts no positive answer for these validated factors. Hand calculations only, not a native run.

Note: a failed certificate or interrupted evaluation is not proof that F has a factor. A positive result under the two remaining mathematical conditions rules out proper monic integer factors; Gauss's lemma would also rule out rational factors of a monic polynomial. No converse is claimed.
