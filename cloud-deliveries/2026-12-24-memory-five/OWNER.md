# How much may a program hold at once? Four questions

You decided that edition 5 brings a limit on this. Open is how it counts. None of the answers changes what a program finds out, only whether it has room enough to get there.

**Think of a desk.** Loom already limits how long a program works and how much paper it uses in all. The new limit is the size of its desk: what may lie there at one
time. What is thrown away makes room again. A program that needs more room stops and says "no room". It then has given no answer at all, neither yes nor no.

**What is counted:** the digits and lists that the program has made and still keeps, 1 for each job that waits for another, and 1 for each thing that a waiting job holds. It isn't
megabytes. What you give the program at the start isn't counted.

**Who picks the size?** Whoever starts the program. Our examples need between 1 and 165. After "no room", run it once with a huge desk: it then tells how much it needed. And for anyone who doesn't care,
a size that always suffices can be worked out from the two limits that exist already.

## 1. A job's last act is to pass the work on to another job. Is the first one finished?

- *The program that checks whether a number can be divided by three:* **17** if finished, **780** if it still counts as waiting (for 96 digits).
- *The program that checks a proof about a prime number:* **113** either way.

**My lean: finished.** It has nothing left to do. Else such a program needs a larger desk the longer it runs.

## 2. Something lies on the desk that nobody will look at again. Does it count?

- *The proof about a prime:* **113** if it counts, **45** if not.
- *A small test:* a program makes a long list, gives it a name, reads it once and goes on to other work. **1,656** if it counts, **879** if not.

**My lean: it counts**, up to a place that one can see in the program's text. I'm least sure here: giving a thing a name can cost room, as the test shows. But throwing things away at the first
possible moment takes a good deal more building and is hard to check by hand. A later edition can still do it, and every size that was enough stays enough.

## 3. A job waits, with things in its hands. Do these count?

- *The proof about a prime:* **113** if they count, **39** if only the waiting job itself does.
- *A program that solves an equation in whole numbers:* **57** or **24**.

**My lean: they count.** They lie on the desk. If they didn't, a job could hide a thousand things there, and the number would say nothing about a real computer.

## 4. Should the number also be a promise about the real computer?

- *Without it:* you allow a desk of 1,000. The program can still break off halfway because this computer is too small, as today.
- *With it:* the program says first how much memory it needs for a desk of 1,000. If the computer hasn't got that, it doesn't begin. Once begun, it never breaks off for lack of memory.

**My lean: yes as the aim, built as a second step.** Without it the limit still stops programs that hoard, and everyone gets the same "no room" at the same place. With it the limit is worth far
more. But compiled programs must then manage memory in another way, and I can't say yet how much work that is. You would be asked again, with a price, before it is built.

## If you just say yes

You get the first column, and first only the counting. **The promise of question 4 isn't in it yet.** Counting is about a quarter of the work that edition 4 took.

| Desk needed | **if you say yes** | 1 the other way | 2 the other way | 3 the other way |
|---|---:|---:|---:|---:|
| proof about a prime | **113** | 113 | 45 | 39 |
| equation in whole numbers | **57** | 101 | 36 | 24 |
| a table that is changed step by step | **71** | 71 | 64 | 64 |
| divisible by three | **17** | 780 | 17 | 17 |

**If a choice turns out wrong:** edition 5 keeps its numbers for good, and a later edition counts differently. In 2 and 3 it would count less, so old sizes would still be enough. Taking back 1
would make old sizes too small, but I see no reason that could lead there.
