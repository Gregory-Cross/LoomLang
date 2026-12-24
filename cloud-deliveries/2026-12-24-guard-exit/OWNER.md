# 8 · For the owner

**What happens today.** A compiled program has room for a limited number of calls that wait for one another. If a run needs more, it stops, writes "stack guard" in its last line and ends with exit 0, the sign for "all went well". The smallest example is f(x) = f(x) + 1: it never comes back, and the program ends as if it had. Worse: a chain of 65 definitions that each add 1, in a build with room for 64. The evaluator answers 70. The compiled program gives no answer and says 0. Every other limit of a build ends with 3.

Our comparers aren't fooled, since they read the line. A script or a visitor who looks only at the exit is. And no theorem can say "exit 0 means that the record is right" without an exception.

**Nobody wrote down a reason for the 0.** It comes from the first tests, where this stop was ordered on purpose.

**What a yes changes.** In edition 4 this stop ends with 3 and says `stack guard` on standard error. The record keeps every byte, and no price, answer or verdict changes. If the start itself orders such a stop, it stays 0. Edition 3 stays as it is, so the two differ in this for ever.

**My lean (PROPOSED): yes, with the second form.** The change is one condition and one word in the program, four places on the page. The one good reason against it is the late hour: these lines need one more reader who isn't me.

| | Costs now | Costs later |
|---|---|---|
| **Yes** | the other series, which is ready; one reader for 45 new lines; your yes must name the new digest of the page (`c6b16117…`). What was already compiled for edition 4 on the PC is made anew. The evaluator's images stay good | nothing known |
| **No** | nothing. The first form holds, unchanged | the exception stays for ever in edition 4, in its page and in each sentence about exit 0. Only an edition 5 can take it out |

**Beside it, whatever you answer:** the script for visitors says `DIFFERENT` at this limit, which is wrong in both forms. A small repair is ready, for after the freeze.
