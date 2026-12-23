# Simulated independent reader: compact (least liked)
Choice frozen before opening tasks. No program executed; all numbers are paper arithmetic. Start (command, UTC): 2026-12-23T11:15:08Z. Choice SHA-256: 5c565a9f179a42ebb81c2d6f7def693b66f69518d95fed00a43080e19ae18a95.

Selected packet hashes:
- NOTATION.md 98dfc05d1c9412ea53f3bd914b5d9a0df28b1c2fc294c460425160c008ef6659
- P1.txt 418122c58d6bf7f750f8bf9ead36537389229d77ad1af79c05714fde408ff15b
- P2.txt 7051a29a92fa13c37cf3b4a04429623e0832acc5d5d1b848ea30b61784dc7d2f
- P3.txt 8c8cdf289ac06f6c9d85bd6430be56599af4663032776b2891aebf851e3e3157
- P4.txt d6ce7ac5b487bb55510a681d599c2b8b3f19d1648016ce2ac1848fac54b62a19
- P4-planted.txt 0627180da65d588ea0be474e29ec63b1749c4e5c2566fdb88e1929ac82596a77
- P5.txt dd98bbab5722d7ba67c909fd948553c4f9f43431c421d7c2cd99611a9ce69f03
- PRICE-CRIB.md 7731db4fd576cafb70f39c92de586966f99ca07e8fef48e5adfc0241f40e0b33
- READER-TASKS.md a4bdc110ce34401ca5b908ac81ae822b769eacebd9df18362d54672488c48c7a
- SCENARIOS.md c1aa9f74a2f9e80da06264d0971e1a04b3813642e79825f4d680ed1778df8155

## 1. P1 result
3. The operands a=2,b=1 are consumed in that order by sum.

## 2. P1 prices
Entry 1/0; main.a read 1/0; main.b literal 1/0; main.sum add 28/2. Widths 2,1; m=2; p=bits(10)=4. Work 2+1+3(3)+16=28. Result 3 has width 2. Total paid 31/2.

## 3. P1 cut W3 C5
After entry,a,b, paid 3/0 and left 0/5. main.sum is first stop, work refusal. Work requested 28, deficit 28. Construction quote null/undetermined according to the crib on work shortfall (potential widths 2 or 3); exact C deficit 0 because both fit C5. Thus request pair (28,null), missing (28,0). Human paper knowledge that result is 3 is not a paid reference result. No sum paid.

## 4. P1 minimum
31/2. All four reached paid operations are required; reducing W below31 or C below2 prevents committing the add even when other axis ample.

## 5. P2
Input2 >1, ordinal 2, chosen hi, which reads x and returns 2. lo,eq not reached. Entry 1/0; a 1/0; b 1/0; cmp 23/2 (2+1+4+16); hi 1/0. Total 27/2. decision structural, zero itself. Text order is not runtime branch order.

## 6. P3
Entry down once 1/0; then activation x=1:
- a,z at 1/0 each; c compare equal width 1,1 priced 2+4+16+2=24/2; greater branch.
- ar,one0 at 1/0 each; dec trunc subtraction 1−1=0, price 2+1+2(2)+16=23/1; loop ordinary self-tail call costs1/0, replacing frame with x=0 (no extra entry).
Second activation x=0:
- a,z 1/0 each, c compare equal 24/2; eq literal 1/0 yields0. No further call.
One ordinary call (down.loop) and two compare visits (down.c). Totals W=1+2+24+2+23+1+2+24+1=80, C=2+1+2=5. Returns0, sufficient W100,C20. Structural choose unpaid; lo not reached. The price for recursive replacement is visible only because f token maps to ordinary call; not a distinct loop charge.

## 7. P4
Read main.a=4, lit main.b=1; tuple main.pair=(4,1), structural binder main.hold. main.t reads bound tuple, main.i literal1, main.pick get at zero-based index1 returns1. Entry1/0;a1/0;b1/0;pair (h4+h1+2+1)/(2+1)=7/3;t1/0;i1/0;pick(2+bits1)/0=3/0. Total15/3. Structural let establishes binding to obtained tuple without new logical formation, so no structural charge.

## 8. P4 planted
main.i selects zero instead of one (token !i:v:zero). Correct to !i:v:one. Planted returns4 (first field), corrected returns1. Same price 15/3 because both literal prices and index widths are identical. Well formed, wrong intention only.

## 9. P5
Entry check, body root structural check.s0 (final choose truth token). First four paid body sites: check.s4 read input; check.s3 length; check.s5 literal two; check.s2 compare. Input tuple has 2 fields; compare equals two, selects s7 (true), then structural outer truth choose takes the true continuation. It checks number of fields equals 2, not full primality nor validity of certificate. First four prices 1/0,3/2,1/0,28/2 (compare both width2). Entry separate 1/0. I do not decode full primality checker because task is only first boundaries.

## 10. P5 cuts
W2 C10: entry1/0 and check.s4 read1/0 committed. First stop check.s3 length, quote3/2; paid2/0; left0/10; deficit3/0. Length quote known (j=2), work-first refusal.
W5 C10: same read then length3/2 can commit, producing natural2, paid5/2; left0/8. Stops next at check.s5 literal two, requested1/0, deficit1/0. Neither cut establishes mathematical truth or falsity about primality, only a metered prefix, shape observation at the second cut, and an incomplete execution. No result of checker reached.

## Notes
Wrong attempts: none identified before sealing; no execution or comparison used. Main uncertainty is whether crib's null construction rule is mandatory at P1 work refusal: it says "can quote" null, so this is an available projection, not a justified claim of a unique mandated encoding. Numeric C deficit is exact regardless. I took truth case ordinal1 as true based on checker structure; first four paid sites independent of ordinal convention.
Least-liked remains compact. Compact postfix lets one scan P1 and P4 swiftly but hides dependency structure and tail position in P3, gives non-runtime textual branch order, and makes P5 root and the first four paid sites hard to find within long token sequences. E3 rule issues are unknown construction demand under insufficient work, separate construction/work prices, and entry versus call pricing; not a notation fault. No human evidence and no claim of comparative efficacy.
Timing: tasks were solved in one contiguous paper-reasoning pass rather than separately instrumented. Per-task stopwatch timings unavailable, not invented. End timestamp below.
2026-12-23T11:15:51Z
