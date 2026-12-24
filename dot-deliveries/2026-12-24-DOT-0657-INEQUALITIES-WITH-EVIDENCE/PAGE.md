# Can these rational inequalities hold together?
Write each row as a·x ≤ b, a·x < b, or a·x = b (relation tags 0,1,2). Multiply every coefficient and RHS by the same positive D to store integer augmented rows B. The checker takes a tuple `[n,B,D,relations,tag,w,d]`: n unknowns, evidence flag tag 1 or 2, all signed integers encoded with sign 0 and nonnegative magnitude, or sign 1 and strictly positive magnitude. d is a positive natural.

**Code1 — feasible.** w has length n; x=w/d. For each row check the corresponding integer relation between its coefficient dot w and d times its RHS. Strict means strict, not approximately equal.

**Code2 — infeasible.** w has one weight per row. Inequality weights must be nonnegative; equality weights can have either sign. Weighted coefficient columns must be exactly zero. Weighted RHS must be negative, or be zero with at least one strictly positive weight on a strict row. In that second case, summing rows yields 0<0; a strict row with weight zero does not count. The weight scale d cancels, since positive. Code0 rejects evidence only. Budget stop or cap gives no verdict.

**Best value example:** maximise 2x+y subject to x+y≤4, x≤3, x≥0, y≥0. Point (3,1) is feasible with value7. Add improvement row −2x−y<−7. The nonnegative row weights [1,1,0,0,1] on the five rows cancel columns and RHS exactly, but one positive strict weight gives 0<0. Code1 for the point and code2 for improvement prove the attained maximum is 7; neither check alone suffices. For a strict feasible boundary with no attainment, one must not assert a maximum merely from an upper bound.

Ordinary E4 reference checks exact provided mathematical evidence; the finder is untrusted. This is not a solver, compiler or memory claim. Run complete starts with sufficient allowances; no numerical grant is implied by this page.
