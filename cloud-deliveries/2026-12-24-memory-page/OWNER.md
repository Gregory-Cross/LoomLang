# How much may a program hold at once? Three questions

You decided that this limit comes, in the edition after edition 4. Still open is how it counts.

**Think of a desk.** Loom already limits how long a program works and how much paper it uses in all. The new limit is the size of its desk: how much of what it made may lie there at one time. What it is done with goes in the bin and is free again. A program that would put down more stops and says so. Whoever starts it chooses the size, and can start it again with a larger one.

**We count in cells.** Each digit of a number, written in 0s and 1s, is one cell. A list costs one for itself and one for each entry. If the program made the entries too, their digits come on top. The programs in our collection need from 1 to 185 cells.

**It is no limit in megabytes.** What the program was handed at the start isn't counted, however long, nor is the log of its steps.

## 1. What does a waiting job cost?

A program often interrupts one job to do another first. The first one waits, with some things in hand. *Example:* our program that checks a proof about a prime number.

| Answer | Desk needed | For | Against |
|---|---:|---|---|
| **A.** 1, and 1 for each thing it has in hand | 113 | it is what really happened; built and tested | known only after a run |
| **B.** 1, and the most it could ever have in hand | 182 | can be read off the program's text | charges for what never happens |
| **C.** 1, no more | 39 | simplest | a job with a thousand things in hand looks like one with none |

*My lean: A.*

## 2. When is something put down?

*Example:* two jobs take turns. Each does a little, then hands over to the other as its very last act. It has nothing left to do, yet by answer A it still counts as waiting.

| Answer | Desk for 100 turns | for 400 | For | Against |
|---|---:|---:|---|---|
| **A.** When the job is over, and it isn't while the one it handed over to still runs | 879 | 4,295 | simplest; built and tested | such a program needs more the longer it runs |
| **B.** As A, but handing over as the last act ends a job | 15 | 19 | such a program can run on and on | **not built yet**; it looks like a small change, but the numbers come from a small trial program |
| **C.** Each thing as soon as no later step can use it. The waiting job still counts 1 | 105 | 405 | least for most of our collection: 45 in place of 113 in question 1 | not built, more work than B, and hard to check by hand |

*My lean: B.* A now and B later is safe, since no program that ran before would stop, but the test work is done twice.

## 3. How is an answer with repeated parts written down?

*Example:* take 7. Make a pair of it with itself, then a pair of that pair with itself, 18 times in all. That needs a desk of 55 cells.

| Answer | Length | For | Against |
|---|---:|---|---|
| **A.** Each part once, numbered, and then only its number | 319 characters | a small program can't fill a disk with its answer | short answers grow: "yes" takes 37 characters in place of 13 |
| **B.** In full, as you decided for edition 3 | 1,048,573 characters | reads as usual | the answer can be far larger than the desk |

*My lean: A,* for the new edition only. Edition 3 keeps your decision.
