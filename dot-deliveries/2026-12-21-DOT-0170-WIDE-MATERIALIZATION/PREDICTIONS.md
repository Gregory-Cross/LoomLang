# Frozen predictions for card 0170

Frozen UTC: 2026-12-21T23:39:22.837097630Z

- Take only the two actual-operand multiplication descriptors; both sides prepare independently as 2^65536 before price application. One canonical argument node joins the initial none node. The logical-width fixtures are not run.
- The argument width is 65,537, and the documented invoice is (131,074, 131,074, 0, 4,295,098,369) with total 4,295,360,517. Exact funding builds once; one-less latches insufficient with no callback or product in that trace.
- Operand and product have normalized base-2^30 lengths 2,185 and 4,370, one nonzero limb each: (index 2,184, digit 65,536) and (index 4,369, digit 4), respectively. Decimal conversion methods should agree byte-for-byte; no full integer-to-decimal runtime formatting.
- Forty single selectors times two descriptors times three paths give 240 cells, of which 24 use an altered multiplication price. Changing any of A, R, W makes fixed-funding both paid and regenerated-reader-only both stopped; changing T does the opposite. Joint regeneration continues to compare equal, with the exact case paid and one-less stopped. Predicted disagreements by path: 8, 0, 8; 120 paid subject traces total; 216 cells unaffected by their change.
- Projections separately retain comparison, pricing, funding, paid construction and contents. Bind paid output to verified actual product artifacts by operand pair; stop an invalid trace with no construction artifact. Product, operand and store mutations should fail independent replay.
- Limits before each materialization: 262,144 bits per number, 80,000 decimal digits per rendering, 6,000,000 limb pairs per distinct product, 1 GiB process memory. Comparisons run serially. Any reached cap is CAPPED, not evidence; no native run, experiments on cryptography, or performance conclusion.
