# Expectations, written before opening the result

Time: 2026-12-23T12:08:27Z. Read so far: the task, the common brief, EDITION.md E3-a to E3-d, SHEET.md, WRITE.md, the reviewer's evaluator. Not read: any file of the result.

What must be checked
1. A source change keeps the answer only if the ending is kept for every input: value, failure, no end. A condition must speak of all three.
2. An expression that is left out may never end, or may end in a failure of rules. An expression that is moved under a branch or out of a loop is run on other inputs than before.
3. None is a value. compare of a wrong kind gives option.0, not an order. A case_of on order then gives none and runs no branch. A rule about "equal" or "known" must say that the operands are numbers.
4. A saving formula has work and construction. h of a value is its bits or 1. bits(0) = 1. Compare has a different price at equal width.
5. Documents: names of parameters and sites, one use of each site, no case_of as operand, unused definitions, zero parameters.

Where I expect a gap
- A let whose name is read under a branch: the let runs always, the expression only on the branch. The saving can be negative.
- Replacing get of a tuple by the field: the other fields are then not run. They may fail or not end.
- get with a literal index: the read of the literal costs 1, and the wrong kind has another price (h + h + 1).
- Inlining: the parameter read 0, 1 or n times; order of evaluation; the argument runs under a branch or in a loop; names collide; a self call or other callers.
- Loops: an invariant that is computed only on some turns, or a loop with zero turns, or a loop that jumps (a self call in tail position) and one that does not.
- Reuse of an order: the program may tell none from an order.
- Grants: a stop comes when the total passes the grant, so both totals not larger means the new program returns. I expect this to be a theorem for results, and not for the place of a stop.
- The tool: it probably handles root definitions only; I look for rules, self calls, colliding names, and a helper with several callers.

How I will test
One generator per row, with random e and f of all kinds, at least 1,000 instances inside the condition as written, and a second set just outside it. Old and new programs run in the reviewer's evaluator without limit, a sample in the reference evaluator. Planted: one wrong formula and one wrong rewrite, each must be reported.
