# How a run can end
Edition 3 is a draft. This page talks about its reference evaluator, not a proof of the compiler.
A start contains a program, its input and two allowances: work W and construction C.
Construction counts new logical cells, not the computer's memory in bytes.
The evaluator decides a start before entering the program.

## Before the run
A badly written document is a tool error: exit 2, a diagnostic on standard error, no record.
If you omit W or C, or offer a handle that isn't admitted, a well-written start may still be refused.
One such pre-entry fault produces one report on standard output, exit 0, and no payment.
Several such faults give an exact count, exit 2, and no canonical record.
Document errors come first. With the ordinary observer, selection faults are ignored after syntax.
With linked-exact, a zero visit and an unknown site are two separate grounds.
An unused positive visit of a known priced site is allowed.

## Once it enters
Entering costs 1 work. Each literal or local read costs 1 work and builds nothing.
Each operation obtains its operands in order, then checks whether its price fits both remaining allowances.
A price that fits exactly is affordable. Running out of balance isn't by itself a stop.
In first.json, x=5, adding 2 costs 33 work and 3 construction after three work paid.
With W36,C3 you get result 7, with nothing left. With W37,C4 the result and payment are unchanged.
With W35,C3 the addition is unpaid; it asks for 33 work when 32 is left.
With W36,C2 it is unpaid for construction; with W35,C2 work has priority.
The paid prefix is retained; a refused operation never consumes any of its requested pair.
An arithmetic work refusal may not determine the exact construction price; it can still report a deficit bound.
A child's refusal prevents the waiting parent operation from quoting. Later operands are not run.
With W0, entry itself refuses, no payment. A final paid step may leave balances zero.
A result can be none, option.0(⟨⟩), including when a primitive gets the wrong kind of value.
None is a result, not a refusal, and wrong-kind primitives have their own price.

## Calls and choices
A written ordinary call costs 1 work after obtaining all arguments; the body has no second entry fee.
A ruled call tries heads in order only after that call pays. Matching is free.
If no head fits, the call was paid; the run ends with a failure naming the definition and its arguments.
A stopped call does not choose a rule. A stop in a matched body keeps the paid call and selection.
A definition can call itself. Even replacing the current activation pays for that self-call.
With finite work, endless calls eventually refuse a price if no other limit ends the attempt first.
A structural choice or let takes no separate payment; it can finish at zero left.

## What you see
A return, allowance stop or unmatched-call failure has a final projection, exit 0.
The ordinary observer shows the result, stop or failure; paid steps are in the private record.
Linked-exact also reports the selected paid visit's debit and remaining allowance just after it.
If it never paid, the selected debit is zero and availability is the final allowance.
A pre-entry report is not a projection, and a tool error is not a paid run.
A scheduled reference interruption may have a complete stop projection and retain payment. An external interruption with a missing final record, process error or transport failure is incomplete, not an answer.
Don't treat a partial stream as a completed run. A compiled image can have additional controlled stops.
The table-reading helper checks some arithmetic, not the truth or completeness of a run.
Save the start and record together. The Linux launch helper may keep an earlier record on error.
Check which start and ending you actually have before treating the record as new evidence.

## Try it
With a matching Linux reference evaluator already built, in docs/start, use this counted-stdin form (substitute the evaluator’s path). The current binary has not been rebuilt in this page check:
```sh
evaluator mine/first ordinary program-stdin "$(wc -c < first.json)" < first.json
```
Use your evaluator's actual path, and replace mine/first by the file's batch/start joined by a slash.
Try [a ruled failure](unmatched.json) and [a scheduled stop](interrupted.json) too; use their own batch/start.
