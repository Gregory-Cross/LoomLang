# Thirty rules that a second evaluator easily gets wrong

Written from `compiler/m2/editions/E3/EDITION.md` alone, before any file of pull request 3 was opened.
Each line says what a right program does (SOURCE, the section in brackets). Nothing below has been changed since; the findings are in `RULES-FOUND.md`.

1. bits(0)=1, so a zero operand has width 1 and a zero result costs 1 construction (E3-b).
2. Add: work a+b+(m+1)+4p+2(m+1), p=bits(2(a+b+2)); construction is the exact width of the sum (add.natural).
3. Sub is not symmetric: work a+b+a+4p+2(m+1), with a the left width; the result is cut off at 0 (sub.natural).
4. Compare: a+b+3+4p+1, and 2m more only for equal widths; construction 2, once (compare rows).
5. Wrong kind in Add, Sub, Compare: h(x)+h(y)+1 work, 0 construction, h=width of a natural, 1 for every tuple and case; the result is none (wrong-kind rows).
6. get inside: 2+bits(i), and the size of the tuple plays no part (get.inside).
7. get outside and wrong kind: h(t)+h(i)+1, so an index with a natural of w digits costs w; index = length is outside (get.outside, get.wrong-kind).
8. get: the requests of both answers are funded before the position is decided. A shortage shows no answer (E3-b, "For get").
9. length: 1+bits(j) work and bits(j) construction, also for j=0, that is (2,1); a wrong kind h(t)+1 (length rows).
10. tuple.form: s+j+1 / j+1, s sums h with repetitions; the empty tuple is (1,1) (tuple.form).
11. case.form: h(v)+2 / 2, h of a natural payload is its width, also if an equal value exists (case.form).
12. call 1/0, literal 1/0, local 1/0 at each read, entry 1/0; let, analysis and matching free (E3-b).
13. Work is decided first. An event short of both ends on the work axis; what fails pays nothing (E3-b, "work first").
14. For Add and Sub the construction is measured only after the work is funded; with W<w the axis is work whatever C is (E1-d in E3-b).
15. Operands are evaluated left to right, and both before the quote; one that stops or fails suppresses the rest (arguments.order).
16. An analysis on the same choice and an unmapped number goes to else; any other subject gives none and skips else (E3-c).
17. A bare none is accepted in fields, payloads, subjects and call arguments, and no start is refused for an operand that ends in an unmatched call (E3-a, E3-c).
18. Rules are tried from the first again at each activation, also after a self call; the first complete match counts (E3-c).
19. A constructor pattern without a child needs the empty tuple as payload; kind and full tag are tested before the descent (E3-c).
20. A failed match keeps the paid call, and the failure of the nearest call goes out through every open site, with all arguments in order (E3-c).
21. An arm binding hides nothing of `f.r0.b0`: the variable b0 of rule 0 and the first arm at a site r0 are two binders (E3-a).
22. A site may stand twice only as the two operands of one prim; it is evaluated twice and counted once (E3-a).
23. Parameters are hidden in ruled bodies, subjects and else do not see the arm binding, a let initializer does not see its own binder (E3-a).
24. Missing W, C or both is one ground, but a missing `grant` is a document error; zero is present (E3-d).
25. A redeclaration of a built-in and a repetition count separately, so option/2 twice gives three grounds; a name with no unique resolution gives neither a missing-name nor a count ground (E3-d).
26. Roots are walked with multiplicity: every path counts, a missing or unequal count one ground, the number against the stored count another, and the walk goes on into the children (E3-d, contract 36, with its three bounds).
27. Coverage counts distinct valid numbers; repeated numbers are range-checked again; a choice of count zero with no branch is covered (E3-d).
28. ordinary ignores a selection fault, linked-exact counts a zero visit independently of the occurrence, and a let, an analysis or a non-entry definition's `entry` is structural (E3-d).
29. The B14 screen: only at live sites, rules only through the first all-variable head, let bodies peeled, not through calls, exit 2 also with no work; and it applies only at zero grounds (E3-d).
30. Interruption: before-quote pays nothing, hold gives everything back, commit keeps the debit; the target must be a priced site and a positive visit, and one never reached has no effect; a zero W is still a start (E3-e).

Not among the thirty since the pull request writes no records: names of formed values, the origin of a none, `bound_at_prefix`, and the order of the lines.
