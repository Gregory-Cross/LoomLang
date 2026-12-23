# Blind final review, task 04
Start UTC (command): 2026-12-23T14:22:28Z
Program finished UTC (command): 2026-12-23T14:22:51Z
Read only the round-3 notation and REVIEW-TASK. No execution or evaluator inspection.

Design: verify evidence length against saturating len(values)-1. Then scan evidence positions from 0 to n-1. Check each adjacent value pair in ordinary natural order first (a decreasing pair fails even if saturating subtraction would match). Compare the exact difference on the nondecreasing path to the corresponding evidence. Recurse with index +1. Empty and singleton values both require empty evidence and return 1. Every access is in bounds on the stated shape. The decreasing natural measure n-i guarantees termination on all stated finite input tuples; physical allowances still depend on the harness.

Manual checklist: declared numeric constants 0 and 1 exactly once; each definition has an explicit root, distinct occurrence sites and parameters; arguments of calls in written order with matching arities; branches have separate reads; all child occurrences are referenced once in their definition; chooses are exhaustive, with no choose used as an arithmetic, get or length operand. No let or branch payload binding needed.

Uncertainties: the examples give no concrete upper arity limit beyond exact arity; this implementation uses 7 parameters in two helpers. Input sizes/allowances are unspecified; no run validates resource sufficiency or reader grammar. Assumed ordinary natural compare order follows the example.
