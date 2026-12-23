# For the owner · the limit on what is alive

1. A third limit is to stop a run when too much is held at one time.
2. The proposal works. Six programs that count it agree, among them today's evaluator with a trial patch.
3. With the limit off, the patch changes no byte of any earlier result I could run.
4. The limit counts cells, not bytes. The start and the printed result are free.
5. A small run can still print a huge result: one with a peak of 83 needed 5 gigabytes, only to print.

**Question 1. What does a call that is still open count?**
6. The proposal counts the largest number of things that any written path of its body could hold.
7. Then a branch that is never taken can stop a run that builds nothing (203 cells instead of 1).
8. My lean is another rule: one cell for each open call, and one for each thing it keeps while it waits for another call.
9. It counts what is really there, and a program changes its number less when it is only rewritten.
10. If you say no: the proposal stays. It is sound too, but writers meet stops that nothing in their run explains.

**Question 2. Must every run give this limit, as with work and construction?**
11. My lean is yes. A record then always says under which limit a run was made.
12. If you say no: a run without the limit is allowed, and each record has to say that it was missing.

**Question 3. Does this limit come in the same edition as the seven new operations?**
13. My lean is no: the operations first, this limit in the edition after them.
14. The operations change no old rule. This limit adds an end to nearly every step, in the evaluator, the compiler and the Lean text.
15. If you say no to that and want them together: one change of records instead of two, but the operations wait for all of it.
