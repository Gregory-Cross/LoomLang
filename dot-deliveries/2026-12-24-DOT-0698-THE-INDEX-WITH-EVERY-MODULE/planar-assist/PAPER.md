# 11 countE, independent arithmetic check of the proposed next step
SOURCE: actual Planar program countE body, prior PlanarFirst694 width theorem and current four frozen author modules. Review from the displayed BExpr/BCall proof terms, not an independent review of whole planar checker.

For each ordinary iteration j<m, c≤j, and every needed edge endpoint and root row must be present and bounded by B. The nested root query takes 5 paid local/literal units and four inside-get tariffs gB. The equal-root helper's argument r adds u, ordinary call u, helper cap 5u+qB. The true branch increment adds 2u+aB, false branch u. Thus the worst prefix from these conservative per-item caps is 14u+4gB+qB+aB; supplied prefixCap 20u+4gB+qB+aB is safe (slack6u). eqCap itself 5u+qB versus its compare operands 2u+qB and returned truth literal u, slack2u. This is an upper, not exact price; caseOf has no source BExpr debit separate from argument/body costs. Verify constructor hypotheses in kernel, not just sum.

Outer guard 2u+qB, four unchanged recursive args 4u, successor 2u+aB, prefix cap, then call u: 9u+qB+aB+prefixCap; supplied countEStepCap 15u+qB+aB+prefixCap safely adds six additional work units. End cap 3u+qB. Hence sumB(m−j, countEStepCap B)+3u+qB is sufficient conditional on all typed source premises and exact source composition.

Induction: j=m terminal returns c. When j<m, c'=c or c+1, c'≤j+1 and c'≤c+1; index j+1≤m and remaining m-(j+1) one less. Recursive output v≤c'+m-(j+1)≤c+m-j. Existing width invariant uses bits monotonicity from j,c,c+1,j+1≤m, plus explicitly bounded root r and nested endpoint/root-cell widths. Typed tuple lookup and nonempty root row required even if equality is false. No claim on wrong-kind inputs or actual source whole driver, other loops, grant entry or width outside premises. A source BCall theorem does not itself count the complete entry grant.
2026-12-25T04:27:11Z

Closed form from actual tariff definitions (put k=bits(4B+4)): prefixCap=(13B+35+8k,B+2), countEStepCap=(22B+57+16k,2B+4), end=(4B+7+4k,2). Thus conditional helper-body grant for r=m−j ordinary iterations:
W = r(22B+57+16k)+4B+7+4k,
C = r(2B+4)+2.
This arithmetic expansion is a paper consequence of the proposed cap definitions, not a completed source theorem unless the four corresponding Lean modules compile. Whole planar program 11 still has other loops and entry charges.
