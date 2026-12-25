# Supplemental smaller square-bill candidate (frozen before proof/results)

Retain the proved base-tight parameters L, M=L+E1, X=L+2E1
and all other bills from TIGHT-FORM. For an ordinary nonnegative
weight square step, the exact source arithmetic has seven
multiplications. Three multiply evaluated polynomial parts
(width≤M each); two multiply weight (width≤L) by square-part
sum (width≤X); two multiply coefficient-only mass or its square
and weight (width≤L each for the actual operand pair).
Because G_i²≤K even when weight is zero, coefficient-only
square also has width≤L. All seven constructed results remain
≤X. Thus retain the old uniform conservative add/get/etc rows,
but replace the seven uniform multiply work bounds by these
individual operand-width products and linear terms, with
common safe p=bits(4X+4). The resulting per-body pair is

    fineF2 = 3*M² + 2*L*X + 2*L² + 67*X + 30*M + 30*L + 96*p + 99
    fineC2 = 16*X + 6.

For E1≥0 L≤M≤X, the candidate is no greater than the
already-proved base-tight square bill. Negative-weight/base
branches have no multiplications; they are covered by the
remaining non-multiply work budget. Only claim this refinement
as proved if the actual source cap joins and kernel checks.
No source rewrite, native run or hostile value probe.
