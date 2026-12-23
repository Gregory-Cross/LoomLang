# Expected, written before the comparisons (review of DOT-0373)

**Order not fully kept.** Read before this page: the brief, PROGRAM-INPUT.md, MUL.md, CASES-MUL-KIND.md, and, by mistake,
three pages of the author: READ.md, DESIGNER-PAGES.md and BUILD-COMMANDS.md. Their figures are known to me, so this page is no blind forecast.
Not opened yet: REPORT.md, HELPER-PROOF.md, the programs, the scripts, SUMMARY.json, all raw records.

What I expect, from the language pages:
1. The base evaluator has no executable `["prim","mul",..]` row on `a3b-pair` (PROGRAM-INPUT.md lists add, sub, compare there, divmod only on b8). So every new program should be refused by it, and every new-side claim depends on another build.
2. Work of a natural product by MUL.md: with a, b the widths, R=a+b, p=bits(2(a+b+2)): a+b+R+8p+2(ab+R); construction bits(xy). By hand 0x0 gives 42, plus two local reads 44; 0x3 gives 48+2=50.
3. The recursive program should lose to the primitive once both factors are positive and not tiny, and win at a zero factor, because its first guard returns at once.
4. Large factors: the primitive's work holds 2ab, a doubling ladder's grows at least with the product of the widths too. So the saving should stay a factor, not vanish. To be measured.
5. Equal answers for natural arguments with a sufficient grant. With an exhausted grant the stops differ in place and in kind; there are grants where exactly one of the two finishes, in both directions (a zero factor gives the direction where the old one alone finishes).
6. Wrong kind: the primitive returns none at price hL+hR+1. The old helper goes through compare, sub and case analysis; a wrong-kind compare gives none, and a case analysis on none of another choice gives none again. Whether the first argument zero hides a malformed second one must be tried.
7. The checkers should refuse malformed certificates before arithmetic. If a shape check is missing in one place, old and new may differ there. To be tried on every family.
Written (clock): 2026-12-23T12:07:23Z
