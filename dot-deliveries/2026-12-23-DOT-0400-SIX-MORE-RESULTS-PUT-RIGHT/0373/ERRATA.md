# Errata to REPORT.md and DESIGNER-PAGES.md (from the independent review)
SOURCE: runs of the review, folder cloud-deliveries/2026-12-23-review-of-faster-lookup/0373. The delivered files stay as they are.

1. Break-even. "Every one has zero factor" and "all tested positive pairs" hold for the library's nmul only; the grid contains no other product.
   In the prime checker the old mul and mmul answer at once when a factor is 1, so there the new helper also loses on positive factors:
   mul(1, 1024) costs W 106 before and 124 after; mmul(1, 1, 2) costs 100 before and 117 after (both with the same small wrapper).
2. A whole checker can become dearer. "new_loses 0" in SUMMARY.json is a fact about the 1644 inputs, not about the programs.
   SNF with every matrix the 5x5 identity: W 144591 before, 144791 after; with A = D = B = 0 of size 4x4: 80996 before, 82263 after.
3. The library is dearer after the change in 186 of the 7016 rows, 116 of them among the 303 rows of div (SUMMARY.json has these numbers, REPORT.md does not).
4. DESIGNER-PAGES.md points to a file RESULTS that is not in the delivery; the cases are in the archive break-even.
5. Outside the stated domain the helpers differ in more ways than 0 times a wrong kind: ladder returns a pair that holds none where the old one returned none;
   ladder and the remainder return at divisor 0 where the old ones ran until the grant was used up; mmul(7, 1, 5) is 2 where it was 7.
