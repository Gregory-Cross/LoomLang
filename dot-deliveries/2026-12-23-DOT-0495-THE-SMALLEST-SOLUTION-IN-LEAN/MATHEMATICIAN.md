# Pell minimality in Lean — a page
SOURCE: The 0488 program advances the ordinary continued fraction of √d.
We use its exact natural state (m,z,a,p,q,r,s).
Initial state: (0,1,a0,a0,1,1,0).
Step: M=za−m; Z=(d−M²)/z; A=⌊(a0+M)/Z⌋.
Next convergent: (P,Q)=(Ap+r,Aq+s).
Hypothesis: a0²<d<(a0+1)², so d≥2 and a0≥1.
All program state variables are natural numbers.
Int is used internally for signed identities, not real numbers.
INFERENCE: floorInvariant proves all successive floor data valid.
advanceGuards proves subtraction safe, division exact and Z>0.
posInvariant proves positive p,q,r and denominator monotonicity.
Its determinant p s−r q is always ±1.
The determinant sign reverses at each advance.
tailInvariant uses the NEXT complete quotient M,Z:
M p−d q=−Z r and p−M q=Z s.
Multiplying and adding gives norm p²−dq²=Z(p s−r q).
Consecutive convergents have nonzero norms of opposite sign.
The denominators are unbounded (qGrowth).
For any positive solution X²−dY²=1, choose q≤Y<Q.
Unimodularity writes (X,Y)=A(p,q)+B(P,Q) in integers.
If p/q is above the root, use squared rational comparison.
It gives X/Y≤p/q, by squaring and using Y≥q.
The opposite norm of P/Q forces B≥0.
If B>0, A<0, so X/Y<P/Q, a contradiction.
If p/q is below the root, X/Y>p/q and B>0.
Then A<0 and (X+p)/(Y+q)≥P/Q.
Yet (Xp)²≤(dY²+1)(dq²−1)<(dYq)².
Consequently (X+p)²<d(Y+q)², contradiction.
Thus B=0; norm 1 forces A=±1, positivity forces A=1.
solutionIndex establishes every positive solution is a convergent.
The first +1 convergent has smallest q by monotonicity.
The Pell equation then forces its p to be smallest too.
smallest is checked by Lean without sorry or added axioms.
hitOfSolution proves eventual hit conditional on a positive solution.
SOURCE: 0491's separate existence proof passed a second paper reader.
INFERENCE: universal existence itself is not kernel-proved here.
Neither arbitrary fuel sufficiency nor Loom execution is proved.
Programs/Loop.lean provides a later link once each turn is proved.
The only axioms reported are propext, Classical.choice, Quot.sound.
