# Round 1 JSON reader
Start from command clock: 2026-12-23T14:18:06Z.
Read only TASKS.md and round1/JSON.md. Generated the JSON using a private local writer so that each occurrence has a separately named site and lets carry qualified references; the writer initially had an unmatched Python parenthesis, corrected before emitting. No Loom execution, tests, validation, or feedback attempted.

## Uncertainties
- Get is demonstrated only by its format, not by a successful value example. I interpreted “wrong kind or out of range yields none” as direct obtained value on valid tuple/index, and length as direct natural on valid tuples. If successful get/length instead wraps a result in an option case, this changes almost every task. I did not inspect anything beyond the sheet to decide.
- I assumed compare uses naturals and its case tag ordering exactly as given. I didn't need branch payloads.
- I avoided placing case_of expressions directly inside operands; nested helpers return values rather than using choice directly as a primitive operand. All recursion uses ordinary calls.
- I didn't derive budgets; physical cost and adequacy of the harness grant are outside these programs. Repeated addition may use many work events on large naturals.

## Attempted files
1. 01.json: SUM via indexed recursion, accumulated sum.
2. 02.json: MAX via indexed recursion, compare current against maximum starting zero.
3. 03.json: REVERSE by taking old chain head and prepending to an accumulator.
4. 04.json: SORT-CHECK via evidence-length check, then compare adjacent values and verify each difference.
5. 05.json: EUCLID via subtractive recursion, handle zero before any subtraction.
6. 06.json: SEARCH by tree arity, compare leaf value, search left before fallback right.
7. 07.json: FACTORS via each factor's compare with two, repeated-add product, finish by comparing running product to n.
8. 08.json: COUNT via scan and increment on equality.
9. 09.json: DOT via scan, repeated-add multiplication, running sum.
10. 10.json: CHECK-SQUARE compare lower square against n, then n against upper square.

End from command clock: 2026-12-23T14:18:53Z.
