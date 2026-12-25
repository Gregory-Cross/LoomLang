# A price for a covering table — proposed, typed inputs
A table has L rows (p,r,s), with natural a,b,M and natural fields.
M is the period to be covered; a row claims one congruence class.
The checker tests the row's modular Fibonacci equalities, then scans
each place 0,...,M-1 for a covering row. A yes proves composite
sequence terms under the separately checked typed mathematical theorem.
A no rejects evidence; it does not establish that a term is prime.

Let B be at least 1 and at least the bit width of every submitted
natural a,b,M,p,r,s and L. Width of 0 is 1.
Let K bound each submitted r and s, including mathematically wrong rows.
Choose H=B+2 to account for intermediate addition and fixed indices.
One paid event costs no more than this pair:
    QW=H²+20H+8 bits(4H+4)+32, QC=2H+4.
The proposed count for the whole computation is
    U=42+(125+32K)L+(19+28L)M.
It counts entry, row checks (including modular loops), and coverage.
The proposed sufficient allowance is (U*QW,U*QC).
If K<=M the simpler safe overestimate uses K=M.
If only bit widths are known, use K=2^B-1 and
    Ushort=1024(L+1)2^B+1.
This coarser formula is an upper bound on U when M<=2^B-1.
Neither price is a prediction of actual wall time or minimal paid price.
Both coordinates must be covered; no schedule interrupt.
Large period and row count multiply each other; large raw r,s also
multiply modular checking by L. Width affects QW quadratically and QC
linearly; the width-only short form grows exponentially with B because
the numeric countdown may be large. Actual small r,s need not grow with B.
No theorem about arbitrary values of another shape is implied.
Before relying on the formula, check the final report for source join status.
