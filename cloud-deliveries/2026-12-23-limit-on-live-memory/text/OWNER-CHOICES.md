# The owner's choices

Each has my lean, the alternatives, and what a change would cost later. All are PROPOSED.

| | Question | Lean | Alternatives | Cost of changing later |
|---|---|---|---|---|
| 1 | How long is a binding held? | to the end of its scope | to its last read. Sharper, but new release points in every build | small in this direction: no program that fits stops fitting. A new edition, new records. The way back would break programs |
| 2 | Do waiting calls count? | yes, each with its room | not at all; one each; every reference as it comes and goes | large. All limits that people have written change their meaning |
| 3 | The claim "never more than C" | keep it for the values. With the rooms it is false (see below) | let a call also pay its room in C. Then it is true for the sum too, but the price of a call changes, and a call that jumps must be free | large: prices, proofs in Lean, all receipts |
| 4 | Are the operands still counted at the check? | yes | no: needs a release computed ahead, and allows about twice the storage for an instant | medium. Limits found by trial become too large, never too small |
| 5 | Order of the limits | W, C, L | L before C | small, but every record of a run that is short in both changes |
| 6 | L is missing | report, as for W and C | no limit; document error | none towards "no limit", since such starts are refused today. The way back breaks starts |
| 7 | Do values of the document count? | no | count them once at the start | medium. Every L shifts by a number that is known from the document |
| 8 | Equal values formed twice | twice | once while one of them is alive | medium. It needs a comparison of contents at every formation |
| 9 | Show the largest amount in the last line | yes | leave it out: it can be found from the LiveChecks | small |
| 10 | Say in a refusal by W or C whether L would have been short too | no | yes, where the size is known. E3 does it for C at a refusal by W | small: one more member |

**On 3.** The smallest counterexample is the program that returns its input: C = 0, and one activation of room 3 is open. What is true: the values alone are never more than the construction paid, and the sum is never more than C + ρ·W, where ρ is the largest room in the program. This counts against choice 2. I still lean to it, because DESIGN.md names the frames as part of this limit, and because without them a run can hold W/2 calls and show 0.
