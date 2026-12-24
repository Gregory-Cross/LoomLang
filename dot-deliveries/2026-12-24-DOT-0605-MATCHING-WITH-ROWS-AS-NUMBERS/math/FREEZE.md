SOURCE: bound 0591 math-author/MatchingMath.lean, imported exactly
(unmodified). FORM-FREEZE.md defines packed row, matching sentinel,
left/right cover bit masks.  Prove pure pointwise criteria equivalent
to decoded graph Matching15.Matching, Cover and equal cardinality,
given exact shape (length/range and row/mask bit bounds).  No source
evaluator theorem inferred.  Each matching edge has exactly one
covered endpoint (cover ensures at least one; require not both),
all covered left/right vertices are matched; equivalent to equality
because matching endpoints are distinct and tagged by side.  The
pointwise tests operate on List.range l/r, no actual evaluator data.
Also prove local row AND iff edge coverage, B AND Used=B iff
covered right subset used, and scan-used nondup if time. Lean core
only; kernel standard axioms; one shared slot, 8GiB VAS cap.
