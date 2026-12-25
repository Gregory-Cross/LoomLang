# A second classical nonnegative polynomial without square evidence

**INFERENCE (elementary self-contained proof).** Consider the
homogeneous real quartic in four variables

    f(x,y,z,w) = x²y² + y²z² + z²x² + w⁴ − 4xyzw.

It is nonnegative on all real quadruples: the arithmetic mean of the
four nonnegative terms x²y², y²z², z²x², w⁴ is at least their
geometric mean |xyzw|. Thus their sum ≥4|xyzw|≥4xyzw,
including when some variable is zero. The polynomial is
classically associated with Choi and Lam; no external bibliographic
claim is needed for the argument, and the name attribution was not
independently searched under the input-only constraint.

Suppose f were a finite sum of positive-weight squares of
real polynomials. Absorb each positive weight into a factor
using its real square root, discard zero weights. Each squared
polynomial must be homogeneous of degree two. To see it, let
D be the largest nonzero homogeneous degree among them; the
degree 2D part of the sum is the sum of squares of their
degree-D homogeneous parts. It cannot vanish identically
unless each such part vanishes: at every real point, squares
are nonnegative. Thus D≤2. The same argument applied to the
lowest nonzero homogeneous degree shows no degree less than
two can occur (degree-four homogeneous f has nothing below
degree four). Hence all summands are real quadratic forms.

In such a sum the coefficient of x⁴ is the sum of squares of
the coefficients of x² in the quadratic forms; the coefficient
of y⁴ and z⁴ behaves likewise. These three coefficients of f
are zero. Therefore no summand quadratic contains x²,y²,z².
The coefficient of x²w² can now arise only as the sum of
squares of xw coefficients: the other possible product x²·w²
has vanished. Since f has no x²w², xw is absent from every
quadratic. The y²w² and z²w² arguments likewise eliminate yw
and zw. Thus the quadratic forms use only xy,yz,xz,w².
Every monomial occurring in their squares has an even exponent
of w. In particular xyzw cannot occur, whereas f has its
coefficient −4. Contradiction.

This proves that no finite real-polynomial sum of nonnegative
weighted squares equals f. A fortiori no integer-polynomial
certificate of the program's stated kind can exist, even
after positive scalar multiplication of f. This conclusion
does not claim that a rational-function certificate or a
different polynomial multiplier is impossible.

**PROPOSED page response.** "Some polynomials really are never
negative but cannot be written as sums of polynomial squares.
For instance, the four-variable quartic above is nonnegative
by the arithmetic–geometric mean inequality but no such square
list exists. A 0 or 2 means only that the proposed evidence
does not certify your statement, not that your polynomial ever
becomes negative. You may need a different mathematical
certificate or a nonnegative multiplier as in the Motzkin example."
Do not suggest that increasing the allowance supplies missing
evidence; the checker checks given squares, it does not discover them.

**SOURCE.** The bound two-certificates examples/24-never-negative
README in series/3-program-24.patch already distinguishes no evidence
from false nonnegativity and describes the Motzkin multiplier.
This is a different mathematical example, not a new program run or
a claim of discovering the classical polynomial.
