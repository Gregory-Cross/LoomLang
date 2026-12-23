# Corrections to PAGE.md

None changes a number. All PROPOSED.

| Place | Now | Proposed |
|---|---|---|
| head, *jump* | "is a self tail call as E3-c defines it" | "is a call of the same definition in last place: the root, and from there on the body of a let, a branch or the else (E3-c)" |
| A-c, Values | "a natural its digits, a tuple 1 and 1 for each field, a case 2" | add: "A comparison of two numbers forms a case. A written `⟨⟩` is formed and counts 1. A `get` forms nothing and hands on the field itself. A division by y > 0 forms three values, of bits(q), bits(r) and 3 cells" |
| A-c, INFERENCE | "The number kept is the same at each run of a call, except below an operation that names one child for both positions: in the second run the first result waits as well" | "At one written call the number kept is fixed, plus one for each operation around it that names one child for both positions and is in its second run" |
| A-c, Open calls | "The places of the activation that is running count 0" | add: "So up to b(P) things held, a number that the text of P fixes, don't show in A: 200 names of x and then x take L = 1, and 203 if the last read is a call" |
| A-c, Open calls | "its variables and binders" | "its variables (beside the parameter from which they come) and binders" |
| A-c, last row of the table | "a jump, a read, get, a wrong kind" | "a jump, a read, get, any wrong kind". Also: "A call in last place to *another* definition is no jump and asks like any call" |
| A-d | "with all operands and arguments still owned" | add: "so the values of arguments are in A, but their places aren't in g" |
| A-d | "Nothing is paid or formed" | add: "and nothing of the size of the result is stored". Without it step 4 of the bound has no ground |
| A-d, third row | "Quote, WorkCheck, WorkHold, SizePass, the check of construction, LiveCheck" | add: "(the far row of `shr` has no SizePass; a ConstructionCheck is written only if it refuses)" |
| A-e.3 | "paid or not" | "also if the run is then stopped at \"hold\"" |
| A-e.5 | "n a JSON number,," | "n a JSON number in decimal, of any length," |
| A-e.5 | the rest | the five rules of PRINTED-LIST.md, and: "This replaces, for this profile, the DECIDED paragraph *Size of the answer* of E3-e" |
| A-f.4 | "L is no number of bytes." | add: "The record as a whole isn't bounded by L either." |
| new, A-f.5 | – | "A build that forms less, or lets go earlier, still counts what is said here." |
| A-a | "the full profile of the edition before" | "a4-pair" once that edition is frozen |

BOUND.md: step 2 and the sentence on today's evaluator, see BOUND-READ.md.
