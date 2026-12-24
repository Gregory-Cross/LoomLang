# A design consequence: typo and zero-divisor experiments
SOURCE: extra.py creates ten actual small unary-entry Loom programs, independent from author's examples: remaining stock 8−3; ledger credit7−7; remaining time9−0; balance deficit2−5; reverse displacement0−4; bounded coordinate1−9; signed distance−3−5; removal of a negative credit4−(−2); difference of negatives−6−(−2); signed cross-zero−2−(−9). Each root is isub; compare an otherwise identical program with natural sub, ample budget. EXTRA-STARTS.jsonl contains exact written source docs, EXTRA-RESULTS public result/aggregate charges. All10 pairs completed in candidate. 
| Example | isub | sub | Unnoticed by result? |
|---|---:|---:|---|
| remaining-stock | 5 | 5 | yes |
| ledger-credit | 0 | 0 | yes |
| remaining-time | 9 | 9 | yes |
| balance-deficit | −3 | 0 | no |
| reverse-displacement | −4 | 0 | no |
| bounded-coordinate | −8 | 0 | no |
| signed-distance | −8 | none | no |
| remove-negative-credit | 6 | none | no |
| difference-negative | −4 | none | no |
| signed-cross-zero | 7 | none | no |
SOURCE: all10 price pairs differ (even the 3 result-equal), and 3/6 pairs with only natural operands produce a different value. Author REPORT.md says the typo "goes unnoticed as long as no operand is negative"; that wording is false under its own page if x<y. More precise condition: value undetected iff both operands are naturals and x≥y (assuming the result itself is observed, not later ignored), while exact cost differs by two Work when x≥y. Ten chosen programs are a targeted demonstration, not natural corpus frequency. 
PROPOSED: A static checker offers a warning when sub consumes a value from integer operation or appears in integer arithmetic without proof output≥0; permit explicit deliberate truncation. Add regression x=2,y=5 even when no negative input. Prefer a visibly different operator for intentional truncation; no language decision here.

## Three programs for each of three zero-divisor choices
Actual trial documents in EXTRA-STARTS and the source generator. For each program consider the same consumer under three policies; only trial undefined is present/run. Pair and terminal alternatives are hypothetical value-flow traces, not alternative evaluator builds or metered predictions: they need owner semantics/prices before an actual execution claim. Let P=idivmod(n,0). Pair means ⟨0,n⟩; terminal means stop at dividing expression, no further consumer. 
| Program, actual operands | Trial undefined (actual candidate) | Pair alternative (paper) | Terminal alternative (paper) |
|---|---|---|---|
| Quotient successor: iadd(get(P,0),1), n=7 | none; total[16,0] | 1, a plausible success masquerading as division | run ends at idivmod, no result |
| Remainder magnitude: iabs(get(P,1)), n=−7 | none; total[14,0] | 7; plausible nonnegative residue magnitude hides negative remainder and zero divisor | run ends at idivmod, no result |
| Certificate test: let P; icompare(iadd(imul(0,get(P,0)),get(P,1)), n), n=7 | none; total[31,0] | order.1(empty), exact-looking certificate equality 0*0+7=7 but modulus bound impossible | run ends at idivmod, no result |
All three trial results are none because get on undefined case returns none, then arithmetic/compare propagate wrong-kind none. This is important: **undefined itself can be lost downstream** as generic none if programmer forgets to branch. But none carries no plausible numeric or proof success unless the caller treats none as success (bad caller). In pair alternative all three consumers silently accept plausible meaning; the third is most dangerous, since equation alone passes at d=0 even though r<|d| cannot hold.
PROPOSED lean: keep undefined, since pair violates Euclidean invariant and terminal changes "no primitive fails". Provide an exhaustive analysis rule/certificate check for undefined or tuple and a lint to catch consuming an unchecked division result as a tuple; ensure result type/branch interpretation rejects option.none in success path. Distinguish a deliberate fallback from mistaken quotient. If terminal alternative adopted, new exact failure/stop cause, paid prefix, held-account cleanup and observer projection need owner decision. No assumption of adoption or changed price.
