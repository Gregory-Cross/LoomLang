# 0383 expected, written before lister.py, model.py, compare.py, REPORT.md, FREEZE*, FAULTS.tsv and reader/ were opened
clock 2026-12-23T12:07:55Z
Read so far: DEFINITION.md, PROGRAM-INPUT.md (document, prices, E3 sections, analysis and rules), EDITION.md, one reference run of my own.

## My counts (enum0383.py, from the definition's productions)
1 recurrence 5 listed 5 distinct 5
2 recurrence 35 listed 35 distinct 35
3 recurrence 410 listed 410 distinct 410
4 recurrence 5525 listed 5525 distinct 5525
5 recurrence 81640 listed 81640 distinct 81640
6 recurrence 1284305 streamed 1284305
Sizes 5 and 6 are counted by listing too, which the author did not do.

## What the definition leaves open
1. T_b(1)=4+b needs exactly four closed one-site forms, but five labels are named (0, 1, 2, empty, none), and the language also has the one-site empty tuple formation. Which four is not said. The count can't tell; only the comparison of the sets can. My guess in CLOSED: literals 0, 1, 2 and empty.
2. "7 T_b(n-1), each unary form and repeated binary primitive": I read length, one-field tuple, c.0, c.1 and add/sub/compare on a repeated child. Not said there.
3. The heads of the one-rule and the two-rule definition are not said.
4. "All programs up to size 4" can mean only this grammar; the page says so itself.

## What I expect to be missing against the edition's page
Empty tuple formation and tuples of 3 or more; option/order/truth as written constructors and analyses; analysis with both arms and an else, arms in the order 1, 0, else only; calls inside an expression, two calls, two parameters, a call in a called body, recursion and jumps; unmatched calls; nested patterns; numbers above 2 in the pool, tuples and c cases in the pool; two declared choices; pre-entry reports beyond a few.

## What I expect the evidence to be worth
Good for one operation over small values, a let, one branch, budgets at sizes 1-2. It can't see: widths from 3 bits on as pool inputs (carry beyond the small sums), third position in a tuple, index 2 or more, second activation of the same site beyond one call, anything with recursion, hits on compound values that need two formations of equal content plus a use (size: tuple(length 0) twice = 5 sites).
A model written by the same author from the same page can share a misreading with nobody but itself; the evaluator is the other side. Fields left out of the comparison are the main hole.

## Own prediction planned
A small evaluator of my own for this grammar (own.py): order of events, site, visit, activation, request, debit, balances, name of the result reference, interned, structure lines, result text, linked sample, cut with deficits. To be compared with the reference on every program of sizes 1 to 3 and a drawn sample of sizes 4 and 5, with full, drawn small and one-short grants; and on programs outside the grammar.

## Expected verdict
PASS WITH NITS if the set is the one the counts describe and the compared fields are named; RETURN if the set or a count is wrong, or if a claim says more than was compared.
