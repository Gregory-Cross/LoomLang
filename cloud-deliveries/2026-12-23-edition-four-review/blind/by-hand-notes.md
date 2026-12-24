# Notes of the blind reader

Observer `ordinary` for all twelve. None is a document error and none has a ground: every member and name is allowed, every choice is `option`/2 with numbers 0 and 1 in range, both allowances are given, all handles map, and the B14 screen finds no analysis as an operand of a priced primitive. All pairs are [work, construction]. "Head" = entry and two reads, 3 work.

The scripts `work/type.py` and `work/runs.py` hold each decision as literal data; they only sort, copy, add and subtract. Controls: typed the same way, the division line of E4-i comes out byte-identical, and the hand-worked prices agree with the formulas of `descriptor.json`.

- **s01-mul** 13·11 = 143. a=b=4, R=8, p=bits(20)=5, T=40, γ=2(16+8)=48, w=8+8+40+48=104, c=8. W 197→93, C 20→12. Stage ranges 0..min(4,8)−1. Result 143. 5 lines.
- **s02-mul-refused-work** a=1, b=5, R=6, p=bits(16)=5, T=40, γ=2(5+6)=22, w=74 > 57. S = set {1,5} (from the headers, min(a,b)=1), C=4, D = {0,1}: undetermined, minimum 0. requested [74,null], deficits [17,null]. 5 lines.
- **s03-divmod-refused-construction** 45 = 6·7+3. a=6, b=3, B=4, K=4, L=3, R=10, p=bits(22)=5, T=44, γ=8+104+6+3=121, w=9+10+44+121=184 ≤ 397. c=3+3+2=8 > 7: SizePass (with subtract, q>0), ConstructionCheck deficit 1, Release [184,0]. requested [184,8], deficits [0,1]. 5 lines.
- **s04-short-get-shl** 5 divmod 1000: a=3, b=10, K=1, L=3, R=7, p=bits(30)=5, T=40, γ=7, w=67, c=7; forms 0, 5, ⟨0,5⟩ as formed 1, 2, 3. let-extension at prefix 4. get at 1 gives formed 2, at 0 gives formed 1, 3 each (index width 1 ≤ bits(2), so one index access). shl 5 by 0: a=3, b=1, u=1, R=4, p=bits(12)=4, T=16, γ=1+1+4=6, w=30, c=3; not certified (1 < bits(320)+2). Result 5 = formed 4; it is a new value although equal to an operand. The pool has a zero, so `canonical_zero` is there and literal `z` has the standing name. 13 lines.
- **s05-shl-certified** b=41 ≥ bits(47)+2=8: certified. a=3, l=2^40, u=2^41−1. S = 2^40+3 .. 2^41+3−1; with C=100 `minus` is 100 and 101; minimum = lower end; short. requested and deficits [null,null]. 5 lines.
- **s06-shr-far** a=10, b=41 > bits(10)=4: far. R=1, p=bits(24)=5, T=20, γ=1, w=51+1+20+1=73, c=1 = C. No SizePass, header_size in Quote, `[]` in Stage. Result 0 = formed 1. 5 lines.
- **s07-computed-zero** 7−9: a=3, b=4, m=4, p=bits(18)=5, w=7+3+20+10=40, c=1, 0 = formed 1. Then 7 divmod formed 1: b=1 and zero mark, divmod.zero, p=bits(12)=4, T=0, γ=1, w=3+1+3+0+1=8, c=3, tuple = formed 2 with slots standing zero and `x`. No zero in the pool, so no `canonical_zero` in start_context. Result ⟨0,7⟩, five accesses. 7 lines.
- **s08-rule-xor** call paid [1,0], commit 3, activation 2. Rule 0 rejected at the header (different-tag, depth 0), rule 1 matches with w = `v`. f.o is read twice (visits 1, 2). 12 and 12: a=b=4, R=4, p=bits(20)=5, T=20, γ=5, w=37, c=4, size ranges 3..3. 12 xor 10 = 6: w=37, c=3, size ranges 3 to 2, stage 0 to 2. Result 6 = formed 2. Coverage unestablished, effect unmatched-call. 10 lines.
- **s09-or-stop-at-commit** analysis-enter after the entry. 9 or 20 = 29: a=4, b=5, R=5, p=bits(22)=5, T=20, γ=6, w=40, c=5. Size: only operand 2, 4..4 (min(5,4)=4 < c). The stop stands beside the commit; paid [43,5], 4 commits. One analysis-subject-cut with available [257,35], then the projection with the cause only. 7 lines.
- **s10-wrong-kind** ⟨6,6⟩ divmod 0: divmod.wrong-kind, w=1+1+1=3, result admitted none, nothing formed. 6 shr 0: a=3, b=1 ≤ bits(3), l=0, R=3, p=bits(10)=4, T=16, γ=1+3=4, w=27, c=3; stopped at hold: HostStop, Release [27,3], nothing paid, paid so far [8,0], 6 commits. No Stage. 8 lines.
- **s11-short-refused** a=3, b=9, R=7, p=bits(28)=5, T=40, γ=7, w=66 > 27, c=7 > 5. PairCheck, both false, axis work, deficits [39,2]. 5 lines.
- **s12-equal-then-and** 200 divmod 201: a=b=8, B=9, K=1, L=8, R=12, p=bits(36)=6, T=9+48=57, γ=18+56+16+3=93, w=178, c=3+1+8=12: exactly pays, C becomes 0. q=0, so no `subtract`. and: R=8, p=6, T=24, γ=9, w=57 > 56. S = {8}, D = {8}: exact, short; requested [57,8], deficits [1,8], Quote [57,null]. 9 lines.

## Doubts and the readings taken

None changed a decision between two equally good readings; these are the places where I had to combine or infer.

1. **Depth of a variable under a constructor (s08).** MEMBERS says of `payload_depth` in "local, of a rule" only "from 0". For `w` in `["con","option",1,[["var","w"]]]` I took 1, from "A child pattern goes on with the payload at depth k+1." That sentence is about accesses, and "A variable makes no access", so the depth of a binding is inferred.
2. **`expected` and `observed` (s08).** "[choice, count, alternative] of the pattern": a written pattern has no count. I took the resolved count 2.
3. **`primitive` at a stop at `hold` (s10).** "each is `"unreached"`, with one exception taken over from E3: `add.natural` and `sub.natural` keep their route at a stop at `hold`". I took it literally: `shr.natural` does not keep its route, though the event is priced and held.
4. **`divisor_classification` for a wrong kind (s10).** "When: the operation is `divmod`". It stands in the table for "`e4_price` of a natural row", so I left it out of the price of `divmod.wrong-kind`, whose own table doesn't list it, although the divisor is 0 there.
5. **`contribution_reads` of the open tuple (s10).** The completed child is the admitted none that a wrong kind paid for. E3-b says "Omit builtin_none from mixed case contributions" and E3-e "omit `builtin_none` from case contribution headers". I read this as a member name that is dropped, not as an item: MEMBERS has "one for each completed child", so there is one item with contribution 1.
6. **`minimum` in a certified stop (s05).** I wrote the power object, by "`minimum` is the point of D if there is one, else D's lower end as D writes it". The form "number or power" agrees.
7. **S against what is known (s02).** S is {1,5} although 1 is not possible for 1·29. By "The zero mark is not used here" (said of `shl`, but as a rule for S as a whole) and the table.
8. **Order of a stop at commit and the open analysis (s09).** "One `analysis-subject-cut` for each analysis entered but not yet selected". The commit is that of the payload, not of the case, so the analysis is open in either case. `available` and `committed_prefix` are those after the paid event: "what is left", "commits so far".
9. **`latest_debit` when refused or stopped (s02, s03, s05, s10, s11, s12).** "the debit of the last commit before": [1,0] each time, the last read.
10. **PROGRAM-INPUT.md.** The supplied file has another SHA-256 than the table of E4-a names. The page foresees it ("so the link can lead to later bytes"). It gives only which byte a refusal names; no start is refused, so I did not use it. E3, MEMBERS, DIVISION-PRICE and descriptor have the hashes that the page names.

I saw no contradiction between the files in what these starts need.
