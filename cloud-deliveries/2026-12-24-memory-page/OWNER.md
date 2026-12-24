# How much may a program hold at once? Three questions

You decided that this limit comes after edition 4. Open is how it counts.

**Think of a desk.** Loom already limits how long a program works and how much paper it uses in all. The new limit is the size of its desk: how much of what it made may lie there at the same time. What it is done with goes in the bin and is free again. A program that would put down more than fits stops there and says so, and can be started again with a larger desk. Whoever starts it chooses the size.

**We count in cells.** Each digit of a number, written in 0s and 1s, is one cell. A list has one cell for each entry, and the entries themselves count besides if the program made them.

**What it doesn't promise.** It is no limit in megabytes. What the program was handed at the start isn't counted, however long, nor is the log of its steps.

The numbers below say how large the desk must be for the run to finish.

## 1. What does a waiting job cost?

A program often interrupts one job to do another first. The first one waits, with some things in hand. *Example:* our program that checks a proof about a prime number, with jobs inside jobs.

| Answer | Desk | For | Against |
|---|---:|---|---|
| **A.** 1 for the job, and 1 for each thing it has in hand | 113 | it is what really happened | known only after a run |
| **B.** 1 for the job, and the most it could ever have in hand | 182 | can be read off the program's text | charges for what never happens |
| **C.** 1 for the job, no more | 39 | simplest | a job with a thousand things in hand looks like one with none |

*My lean: A.* It is built and tested.

## 2. When is something put down?

*Example:* two jobs take turns. Each does a little, then hands over to the other as its very last act. No job has anything left to do, yet by answer A each is still counted as waiting.

| Answer | Desk for 100 turns | for 400 | For | Against |
|---|---:|---:|---|---|
| **A.** When the whole job is over, with all that it handed over to | 879 | 4,295 | simplest, built and tested | such a program needs more the longer it runs |
| **B.** As A, but a job that hands over as its last act is over, and clears its things | 15 | 19 | such a program can run on and on | **not built**, the numbers are worked out with a trial counter. More work on evaluator and compiler |
| **C.** Each thing as soon as no later step can use it. The job itself still counts 1 | 105 | 405 | least for most other programs: 45 in place of 113 in question 1 | not built either. To check the count you must study the whole text |

*My lean: B.* Going from A to B later stops no program that ran before, but means another edition with all its tests. So A now and B later is safe, only dearer.

## 3. How is an answer with repeated parts written down?

*Example:* take 7. Make a pair of it with itself, then a pair of that pair with itself, 18 times in all. The program needs a desk of 55 cells.

| Answer | Length of the answer | For | Against |
|---|---:|---|---|
| **A.** Each part once, numbered, and then only its number | 319 characters | a small program can't fill a disk with its answer | short answers are harder to read: "yes" takes 37 characters in place of 13 |
| **B.** In full, as you decided for edition 3 | 1,048,573 characters | reads as usual | the answer can be far larger than the desk |

*My lean: A,* for the new edition only. Edition 3 keeps your decision.
