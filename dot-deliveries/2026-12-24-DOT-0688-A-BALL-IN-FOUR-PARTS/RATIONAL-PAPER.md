# Rational squared proof (kernel route)

The unit tetrahedral cones need no irrational coordinates. In the first cone the coefficients of the rays (-1,1,1), (1,-1,1), (1,1,-1) are (y+z)/2, (x+z)/2, (x+y)/2, respectively. They are all nonnegative. The other three cones come by flipping two signs; the four cones cover all of rational 3-space, as also follows from the real simplex proof.

For coefficients (a,b,c), the squared Euclidean norm of the represented point is
 G(a,b,c)=3(a²+b²+c²)-2(ab+bc+ca).
It is nonnegative because it equals the sum of squares (-a+b+c)²+(a-b+c)²+(a+b-c)².

For two points in the first cone let (d,e,f) be coefficient differences and (a,b,c) coefficient sums. Then -a≤d≤a, -b≤e≤b, -c≤f≤c. Write D=G(d,e,f) for squared distance and S=G(a,b,c) for squared norm of the sum. At fixed e,f the polynomial G(d,e,f) is a positive quadratic in d. More explicitly, d²≤a², and choosing the endpoint ±a opposite in sign to e+f maximizes the linear term -2d(e+f). So G(d,e,f)≤G(±a,e,f). Repeat for e and f in that order; a corner E=G(±a,±b,±c) exists with D≤E. No continuous minimization or real number object is used.

For corner signs all alike E=S. For other signs, by permuting coordinates and/or negating all signs, we can arrange E=G(-a,b,c). Then E-S=4a(b+c) and
 E+S=2(3a²+(b+c)²)+4(b-c)².
Since (3a²-(b+c)²)²≥0, squaring gives
 3(E-S)²≤[2(3a²+(b+c)²)]²≤(E+S)².
If D≥S and E+S>0, nonnegativity gives
 (D-S)(E+S)≤(E-S)(D+S)
(the difference is 2S(E-D)≥0).
Square, multiply by 3, substitute the corner bound, and cancel the strictly positive (E+S)² to get 3(D-S)²≤(D+S)². If E+S=0 then E=D=S=0. This proves the bound whenever D≥S.

For two unit-ball points, D+S=2(||p||²+||q||²)≤4. If D≤2 the desired result holds immediately. Otherwise S≤4-D<D and 0≤2(D-2)≤D-S. Thus
 12(D-2)²≤3(D-S)²≤(D+S)²≤16,
so 3(D-2)²≤4. This is the rational squared statement for D≤2+2/sqrt(3). The coordinate flips preserve squared norms and distances, so it holds in every cone. A classical choice of index for each point gives a genuine four-colour partition; no constructive minimum-index algorithm is needed for this existence theorem.
