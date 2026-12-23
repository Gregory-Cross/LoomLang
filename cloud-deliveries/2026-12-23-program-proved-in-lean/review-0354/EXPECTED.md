# 0354 · what I expect, written from PAGE.md alone

Read so far: PAGE.md, EDITION.md, PROGRAM-INPUT.md. Not read: program, proofs, prices, tables, fixtures, scripts, reader.

## Checker 1: Smith normal form
Input: m, n, A (m×n), D (m×n), U, Ui (m×m), V, Vi (n×n), B (m×n), q. The page names the fields, but not their order, nor how a negative integer is written.
A correct checker must test, and refuse on failure of each:
1. Whole input has the right kind and arity. m, n are naturals. Each matrix has exactly the stated rows, and every row (not only the first) exactly the stated columns.
2. Each entry is a well-formed integer. The encoding is unique, or every comparison is of integers and not of representations. Minus zero is impossible or harmless.
3. U·A = B, B·V = D: every entry.
4. U·Ui = I and V·Vi = I. This makes det = ±1. One side is enough for square matrices over a commutative ring; it is NOT enough if the shape is not checked square.
5. D[i][j] = 0 for i ≠ j, also in the part right of (n > m) or below (m > n) the square.
6. D[i][i] ≥ 0.
7. D[i][i] divides D[i+1][i+1], for i < min(m,n) − 1: D[i+1] = q[i]·D[i]. Then 0 | x only if x = 0, so zeros come last. q has exactly min(m,n) − 1 entries (0 if min = 0; subtraction in the naturals must not go wrong at min = 0).

Degenerate inputs that must be ACCEPTED with a right certificate: 0×0, 0×n, m×0, 1×1, 1×n, m×1, the zero matrix, rank below min(m,n), negative entries in A, det U = −1, d = 1 throughout, repeated d.
Must be REFUSED: negative diagonal (diag(−2)); diag(0,2) with any q; diag(2,3); non-zero entry off the diagonal in the last column of a wide or the last row of a tall D; q too short or long; ragged rows; U non-square with one-sided inverse; det U = 2 (no integer inverse); natural instead of a tuple; a case (none) instead of a number.
0×n against m×0: the 0×n matrix is the empty list, so n cannot be read off it and must be kept as an explicit number.

A complete theorem says:
- Soundness: result 1 implies shapes, U and V invertible over Z, U A V = D, D in Smith form, hence D is THE Smith form of A.
- Completeness: for every m, n ≥ 0 and every A there are U, V, D and the other fields that give 1 (existence of the Smith form, plus Ui, Vi, q exist; q for 0 | 0 exists but is not unique).
- Totality: any other admitted input gives 0 (no failure, no none, no stop with a sufficient grant).
- Uniqueness: d_1…d_k = gcd of the k-minors. The page's wording "divide consecutive nonzero gcds" is right only until the rank.

## Checker 2: A x = b has no integer solution
Input: A, b, y, g, q, t, r with yA = g q, y·b = g t + r, 0 < r < g.
1. Shapes: |y| = m = |b|, |q| = n, each row of A of length n. 2. All y A columns, exactly n. 3. y·b = g t + r. 4. 0 < r and r < g strictly, r and g as signed integers or naturals.
Consequences: g ≥ 2 follows from 0 < r < g; so g = 0, 1 and negative g must be refused.
Completeness is a real question. For integral insolubility there is always a rational y with yA integral and y·b not; scale by the denominator g: yA ≡ 0 mod g, y·b ≢ 0 mod g. So every integrally insoluble system has a certificate of this form, ALSO the ones insoluble over the rationals (yA = 0, y·b = c ≠ 0: take g = 2|c| or |c|+1, q = 0, t = 0 or −1). So g = 0 is never needed. The page says only "sufficient certificate"; the stronger truth is that it is complete.
Degenerate: m = 0 (always soluble: must never be accepted; y·b = 0, r = 0 mod g); n = 0 with b ≠ 0 (insoluble; must be acceptable, q empty); zero row with b_i ≠ 0.

## Where I guess it could break
a. signed encoding: (sign, magnitude) with −0 or sign other than 0/1, or a pair (p, n) for p − n compared componentwise. b. ragged rows, extra rows never read, or n never compared with row lengths when m = 0. c. get out of range gives none; add/compare with none gives none, and an analysis on `order` of a none gives none: does this end in 0 or in a result that is neither 0 nor 1? d. truncated subtraction. e. off-diagonal part of non-square D. f. chain loop at min(m,n) = 0. g. negative d with matching q (−2, 4, q = −2), sign tested only on the first or not on the last. h. a page that does not say what the encoding is, so that a stranger cannot make a certificate.
Written 2026-12-23T09:43:46Z
