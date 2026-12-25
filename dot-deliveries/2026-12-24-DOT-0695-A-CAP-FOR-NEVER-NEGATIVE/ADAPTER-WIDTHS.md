# Instantiation of the width hypotheses in the typed source proof

**SOURCE.** The exact adapter in two-certificates series/3-program-24.patch
turns signed whole coefficients and weights into pairs of nonnegative
naturals, preserves exponent lists, and computes h and sigma from
offered lists. The source graph's length and index operations see those
nested tuples. The proof does not use the equality of the two sides.

**INFERENCE (paper instantiation, not a parser theorem).** In the Lean
encoding P is a List (Nat × Nat × List Nat) and W a list of triples
Nat × Nat × P. For signed integer c, writing max(c,0) and max(−c,0)
gives their sum abs(c); hence coeffSum, weightMass, termCount and expSum
read exactly the formula's A, weighted mass, number of Q terms and
number of Q exponent positions. The total term count allTerms is m and
allDigits is V. L=h+h−1=t≥1, h≤t because h≥1. Since h=1+max(ceil(max P
exponent/2), max Q exponent,0), each P exponent <t (for maximum
M even, t≥M+1; for M odd, t≥M+2) and each Q exponent <h≤t.
The length of every exponent list is at most N by definition;
each P or Q length is at most m. The maximum in b0 contains all
h+h, sigma, I, E, m, k, N, V, K and ≥4. Monotone width gives all
the bounded length/index hypotheses of whole_budget and its
children. Thus b0≥3, B=b0+2E and the exact formula E=sigma*(t^N−1)
give the remaining width hypotheses. By K's maximum, every individual
Q coefficient-square mass and weight magnitude is ≤K, including the
zero-weight case. Finally coeffSum P + weightMass W = S≤K.
These facts are enough to instantiate the source budget theorem
for every finite mathematical file with the stated typed elements,
whether the proposed polynomial identity is correct or false.

**Boundary.** There is no Lean proof here that arbitrary JSON
bytes are decoded according to those hypotheses; the adapter map
is checked from the bound source and ordinary examples. Nor does
this instantiate the theorem for arbitrary raw values, independently
chosen h/sigma, or digit lists that violate the mathematical
adapter's bounds. That is a distinct problem.
