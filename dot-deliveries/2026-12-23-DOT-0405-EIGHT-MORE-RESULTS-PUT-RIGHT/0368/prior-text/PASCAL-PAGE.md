# A fraction can prove a whole row of identities

Look at Pascal's triangle:
                         1
                      1     1
                   1     2     1
                1     3     3     1
             1     4     6     4     1

Each row adds to a power of two. Row 4 adds to 16. The squares in row 4 add to 70, the middle entry of row 8.
Checking a thousand rows is evidence, but can't prove the next row.

## The trick
Divide each term of a row by its proposed total, 2^n.
Call the resulting term F(n,k): we want every normalized row to add to 1.
Find an auxiliary function G that satisfies

    F(n+1,k) − F(n,k) = G(n,k+1) − G(n,k).

When you sum over k, neighbours cancel:
    [G(1)−G(0)] + [G(2)−G(1)] + … + [G(n+2)−G(n+1)]
    = G(n+2)−G(0).

If both endpoints are zero, the row's normalized total cannot change.
Check row zero (it contains only 1). Induction proves all rows.

For the row sum use the fraction −k/(n+1), multiplied by F(n+1,k), to make G.
For example row 1 → row 2: normalized row 1 is [1/2,1/2,0], row 2 is [1/4,1/2,1/4].
Their differences are [−1/4,0,1/4]. G at edges/positions 0,1,2,3 is [0,−1/4,−1/4,0].
The differences match, cancel, and neither endpoint leaves a charge.

## How can the computer prove it?
Write N=n+1. The ratio between neighbouring terms of F(n+1,k) is (N−k)/(k+1).
The old-to-new row difference divided by the newer term is (2k−N)/N.
Multiply by the nonzero denominators and check the polynomial equality

    (N−k)[−(k+1)] − (k+1)[−k] = (k+1)(2k−N).

Actually expanding both sides gives equal coefficients of k, k², N and Nk.
The checker checks every coefficient, not sampled values. A proposed fraction cannot borrow a lucky result from the first ten rows.
At k=0 the numerator −k vanishes; past the last term F is zero. Denominators N and k+1 are positive in the proof region.
If a denominator is zero, multiplying it away does not justify division; check the edges and the start separately.

## What about other rows?
The same idea discovers a fraction for sums of squares, the Vandermonde convolution, two weighted sums, and three direct telescopes.
The eight exact fractions are in the companion mathematics page. They use fixed forms with explicit domains, not an algorithm accepting every possible fraction.
This is classical Wilf–Zeilberger rational certification, not a new mathematical method.

## Could an impostor fool ten tests?
Claim instead that row n adds to 2^n[1+n(n−1)…(n−9)].
For n=0,…,9 one factor is zero, so all ten sample totals agree. At n=10 it is very wrong.
The exact coefficient checker rejects the changing normalized total instead of trying an eleventh value.

## What ran
A small E3 checker used signed pairs of ordinary natural numbers, additions and comparisons to check the fixed polynomial coefficients.
The reference evaluator returned 1 on eight valid identities and twelve price controls; it rejected all 276 deliberately wrong submissions in the main panel.
An additional eight zero-denominator submissions were rejected; underfunded valid submissions stopped rather than deciding truth.
A yes, together with the proved support, edge and base requirements and the trusted fixed checker description, establishes the indicated identity for every allowed natural parameter.
A bad certificate does not disprove a mathematical identity. A budget stop means we don't know from this run.
The checker has not been proved inside Loom and these runs are Dot's Linux experiment, not compiler acceptance.

Sources: WZ's paper (1990) https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/rational.pdf ; NIST DLMF https://dlmf.nist.gov/1.2 and https://dlmf.nist.gov/26.3 . More source details in SOURCES.md (accessed 2026-12-23).
