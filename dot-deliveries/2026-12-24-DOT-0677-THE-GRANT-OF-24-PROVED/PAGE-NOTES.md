# The grant a user can read

**SOURCE/INFERENCE.** The 0675 formula's largest tuple arity a is unnecessary
for ordinary well-shaped input from the mathematical adapter: the largest
offered arity is at most max(5,m,n+1). Since b≥1, the term
(2b+\operatorname{bits}(\max(m,n)+1)) dominates 3 and that arity width.
So the same H is given by the shorter expression

    H = 2*b + bits(max(rows,unknowns)+1).

For wrong typed row/evidence lengths the general proof keeps all of
0675's H, including actual arity widths. We do not replace their actual sizes
by intended dimensions. Positive width b counts the adapted signed
magnitudes, including point denominator, optimum scale and multipliers. No
coefficient-by-value assumption or valid-evidence assumption hides there.

A user-visible but looser replacement is (b_{\rm seen}=(m+1)(n+2)t), where
t is a positive upper bound on the width of the numerator and denominator of
every displayed rational (sign separate), including every evidence field. A
row of n+1 such values clears its denominators with an LCM no greater than
their product; the resulting numerators have at most (n+1)t bits. The point
clears at most nt digits across denominators. A transformed multiplier has
numerator of width ≤t and denominator of width ≤(n+2)t (the original
denominator times a row scale). Clearing the m transformed multipliers and
the optional 1/objective-denominator uses at most m+1 factors of that width.
Every resulting magnitude and the scale therefore has width at most
b_seen. The greatest input unknown count is not a coefficient. For visible
decimal digit bound d, t=4d is sufficient, as (10^d<2^{4d}) for d≥1,
taking a decimal denominator as the corresponding power of ten.

But this replacement can be much too loose (and the E4 multiplication price
is quadratic in operand widths). **PROPOSED:** let the adapter print its exact
post-clearing width b and the already-cheap sufficient grant beside the
question. Then the user sees all of the parameters directly, with no loss.
Do not display the coarse raw-fraction width as though it were the actual
price or a minimum.

**PROPOSED PAGE SENTENCE.** “For this exact checker take the row and unknown
counts and the largest width of the numbers after the input's denominators
are cleared; the table of Edition 4 event bounds and the formula give a
kernel-checked sufficient logical work and construction grant for the solution and no-solution modes. For optimum mode, the source-count paper bound and measured examples are available, but the final kernel composition remains open. The checker can still say
‘not shown’; this is not a minimum or a machine-storage/time guarantee.”

Cheapest food, hand check: normalized negative rows
(-250,-340,-64,-2000), (-25,-60,-120,-1000), (-1,0,0,0)
with multipliers 207,59,2215 produce
(-55440,-73920,-20328,-473000)=88·(-630,-840,-231,-5375).
The normalized point numerators (0,100,125), denominator 21,
have objective numerator −112875=−5375·21. Other constraints hold as
in the 0675 hand calculation. Thus (m=6,n=3,b=13,H=29) and the unchanged
formula gives (79255,6835), whereas this exact-grant Linux replay paid
(18185,1412), ending system.2. The original price and grant are different
claims.

**Independent formula-only reader.** For one row x+y≤2 with the point
(1,1), solution mode and denominator 1, take m=1,n=2,b=2,J=3,H=6,p=5.
The body-count computation gave V=(162,15,23,7,4,0,4,7,15,4);
the work caps in that order are (1,1,8,7,15,3,53,52,48,56),
construction caps (0,0,0,6,3,2,6,6,2,4).
The scalar dot products are **1990 work and 166 construction**.
The reader saw only the 0675 formula and hand problem, not the program,
proof or measured output. This is a calculation check, not an independent
run or a check of the source premises.
