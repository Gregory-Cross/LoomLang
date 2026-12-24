# Independent page-only reader: negative determinant
Read only delivery/PAGE-FROZEN.md (SHA-256 076ad00301f7d63cdf66b363b867afbe732b3bc641615c7f57a1b6af987f5f35). No library implementation, source, price code or runs seen.

I want a program that measures the signed determinant of a 2×2 natural-entry matrix [[2,5],[3,n]] and then divides the determinant by 4. A negative determinant is meaningful, so truncating natural subtraction at zero would give a wrong result.

The following is mathematical pseudocode, **not a runnable Loom file**. It uses the page's signed library calls, ordinary natural multiplication denoted by ·, and the proposed caller-facing unary main:

    main(n):
        d = subtract(fromNat(2 · n), fromNat(5 · 3))
        qAndR = dividePositive(d, 4)
        return <d, qAndR>

At n=1 the determinant is 2-15=-13. The subtraction must return signed.1(13). The Euclidean quotient is -4 and remainder 3, since -13=4*(-4)+3 and 0≤3<4. Thus predicted value is:

    <signed.1(13), <signed.1(4), 3>>

As a control at n=8, the determinant is 16-15=1, so the output should be:

    <signed.0(1), <signed.0(0), 1>>

The quotient zero must be the canonical nonnegative case. Both inputs are ordinary naturals, all library operands are constructed canonically, and the positive divisor 4 is fixed, so the dividePositive precondition is met.

The page lets me understand the independent sign convention, explicit conversion, subtraction, and quotient/remainder convention sufficiently to calculate these answers. I cannot produce a complete resolved JSON program independently without reading library.json and the pool/declaration/binding encoding. In particular, the pseudocode's tuple and let syntax do not specify source JSON; the page warns that this is mathematical pseudocode, which is good. A novice might also ask whether the library names such as multiply shadow the builtin natural operation, so the dot in my program always means the ordinary natural primitive, not the signed call. The page does not specify what fromNat or negative do on wrong kinds, and says inputs must be canonical: no result is predicted for those excluded inputs. There is no numerical grant recipe, so I can't forecast exact W/C. I have made no evaluator, source proof or compiled run.

PASS for the semantic example and sign convention. Recommendation: provide one small complete unary-main resolved JSON using the actual library merge route if the goal is a page-only runnable starting exercise.
