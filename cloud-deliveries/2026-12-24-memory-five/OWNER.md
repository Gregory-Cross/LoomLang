# How much may a program hold at once? Four questions

You decided that edition 5 brings a limit on this. Open is how it counts. Nothing here changes an answer that a program gives, or what it pays for work.

**Think of a desk.** Loom already limits how long a program works and how much paper it uses in all. The new limit is the size of its desk: what may lie
there at one time. What is thrown away makes room again. A program that needs more room stops and says "no room". That is not a "no" to its question; with
a larger desk it can be run again. Whoever starts it chooses the size.

**The number** counts the digits and list entries that the program has made and still keeps, each job that is waiting for another, and each thing that a waiting
job holds on to. It isn't megabytes. What you hand in at the start is free.

## 1. A job hands over to another as its very last act. Is it finished?

- *Program 15* checks whether a number can be divided by three. For 96 digits it needs **17** if the job is finished, **780** if it still counts as waiting.
- *Program 8* checks a proof that a number is prime. It needs **113** either way.

**My lean: finished.** It has nothing left to do. Else such a program needs more the longer it runs.

## 2. Something lies on the desk that nobody will look at again. Does it count?

- *Program 8:* **113** if it counts, **45** if not.
- *A small test:* a program makes a long list, gives it a name, reads it once, then does other work. **1,656** if it counts, **879** if not. Without the name: 879 either way.

**My lean: it counts, until the job that made it is done with that part of its text.** You can then see from the program how long a thing stays. The other way is kinder, but
needs a much larger change. It can come later without harm: every program that had enough room would still have enough.

## 3. A job waits, with things in its hands. Do these count?

- *Program 8:* **113** if they count, **39** if only the waiting job itself does.
- *Program 10* solves an old equation in whole numbers: **57** or **24**.

**My lean: they count.** Else a waiting job with a thousand things would look like one with none, and question 4 could not be answered with yes.

## 4. Should the number also be a promise about the real computer?

- *Without it:* you allow a desk of 1,000. The program can still break off halfway, because this computer is too small.
- *With it:* the program says first how much memory it needs for a desk of 1,000. If the computer hasn't got it, it doesn't begin. Once begun, it never breaks off for lack of room.

**My lean: yes, but as a second step.** It is what makes the limit worth having. In my measurements up to about 230 bytes were needed for each unit of the number, plus a fixed part. A true promise
needs more: the way in which compiled programs use memory must be changed, and how much work that is I can't say yet. The counting can come first; nothing in it would have to change.

## If you just say yes

Handing over finishes a job; things count until their part of the text ends; what waiting jobs hold counts; first comes the counting, then the promise.

| Desk needed | if you say yes | 1 the other way | 2 the other way | 3 the other way |
|---|---:|---:|---:|---:|
| Program 8, proof about a prime | **113** | 113 | 45 | 39 |
| Program 10, an old equation | **57** | 101 | 36 | 24 |
| Program 14, a table with changes | **71** | 71 | 64 | 64 |
| Program 15, divisible by three | **17** | 780 | 17 | 17 |

If I'm wrong in 2 or 3, it can be made kinder later and old limits still suffice. In 1 a change back would hurt, but I see no reason for one. A frozen edition keeps its numbers in any case; a
change takes a new edition.
