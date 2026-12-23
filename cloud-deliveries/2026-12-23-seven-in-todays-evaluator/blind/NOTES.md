# Notes on model.py (E = EDITION.md, M = MEMBERS.md of the text; numbers are lines)

Changed by the task
1. E51, E52, E57 · gamma of and/or/xor is R+1 (`bitwise='R+1'`), not 2(m+1). Then E57 "all rows but divmod.funded
   have the price of their page" no longer holds, and BITWISE.md is overruled. The walked schedule (stop at column
   c-1, then c emission steps) uses exactly R+1 steps for every pair, so the new price is tight. T and p are unchanged.

Choices where the text is silent or could be read twice
2. E78-93 · xor with a=b=1 is written as the interval 1..1, not a set, since the row says interval; likewise sub and
   shr with one width. `requested` in the event then still has that number.
3. E95 · point and lower end both 0: D is an interval; also 0..0 if the upper end is 0 too (then exact_deficit 0).
4. E95, E99-104 · on a certified stop `minimum` after that merge is the plain 0. exact_width is always null there.
   exact_deficit is 0 if C covers all of S, else null; so deficits is [null,0] or [null,null].
5. E72 · far row of shr: a refused WorkCheck gives S = interval 1..1, event `requested` [w,1], Quote [w,null].
6. E53 and the wrong kinds · WorkCheck passed gives FullHold [w,0] without `replaces`; `route` in the price is the
   row's name for the seven, but `wrong-kind` for add, sub, compare (M, wrong_price), also in `primitive`.
7. M670 · price_row of a division is `divmod.funded` (the only sized division row), not `divmod`.
8. M671 · `profile` is the fixed text `a4-pair`; the checker does not take it from start_context.
9. E114-120 · emission ranges of mul use c = 1 for a zero product, so 0..0 for both operands; the size pass reads the
   whole widths also then. sub reads both operands in full in emission, also if the result is 0.
10. E109 · in divmod.funded, "if q > 0" is taken as x >= y.
11. E152 · a stop `before-quote`: phase `HostStop`, no holds, deficits null. `primitive` is absent, `pending_loops`
   is [] and `pending_primitives` is there, maybe [] (M48, M49, M51).
12. M42 · latest_debit without a Commit is the earlier debit, which the event does not fix: checked as a pair,
   and as [0,0] if nothing was committed before.
13. M966 · at `hold` only add.natural and sub.natural keep their route; compare and the seven are `unreached`.
14. M47, M49 · an empty `pending_construction` or (outside a stop before the quote) `pending_primitives` counts as wrong.
15. E128 · a number 0 as an operand can only be ["canonical","natural-zero"] or formed; the checker says so. The
   admitted none and empty tuple may be a pool label or the `builtin` name; which one is not decided from one line.

Text against pages, text taken
16. DIVMOD.md: gamma 8a(b+1)+2R, replaced by DIVISION-PRICE.md section 1. DIVMOD-ZERO.md classifies the zero by
   identity; the text (E59) by width and zero mark, so a formed zero also takes divmod.zero.
17. SHIFT.md leaves the order of the amount digits open; the text fixes b-1 down to 0. E3's `accesses` in Stage and
   `digit_reads` are gone (E21).

What is not independent evidence
18. The steps of add and sub are the formula 2(m+1) itself; mul has no countable schedule in the texts allowed here.
19. Values are built by Python's integers. A paid shl with a giant grant may exhaust memory: a limit, not a verdict.
20. No record was opened, so the checker has met only lines that it made itself.
