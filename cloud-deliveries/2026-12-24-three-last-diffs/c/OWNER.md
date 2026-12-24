# How much may a program hold at once? Three questions

**What you have to do:** pick one letter for each of the three questions. My choice stands under each table.

**Think of a desk.** Loom already limits how long a program works, and how much it writes in its whole run. The new limit is the size of its desk: how much of what it wrote may lie there at the same time. A program that needs more room than its desk has is stopped, and says so. Whoever starts it chooses the size, and can start it again with a larger desk.

**When?** Loom's rules come in fixed sets, called editions. You decided that the limit comes later than edition 3. The plan is the edition after edition 4. Edition 4 doesn't change.

**We measure in cells, a unit of our own.** A number that the program works out costs one cell for each of its digits, as a computer writes them (7 has three: 111). A list costs one cell for itself and one for each entry.

**Two things are never counted:** what the program was given at the start, however long it is, and the diary of its steps. So this is no limit on the computer's memory in megabytes.

To give you a feeling for the size: we tried the 14 programs of our collection on two inputs each. With answer A to questions 1 and 2 the largest desk that any of them needed was 185 cells.

## 1. What does a waiting job cost?

A program often interrupts one job to do another first. The first job waits, and it still holds some things: numbers or lists that it will need. Their own size is counted anyway. The question is what the waiting itself costs.

*Example:* a program from our collection that checks a proof about a prime number. The numbers in the table go with answer A to question 2.

| Answer | Desk it needs | For | Against |
|---|---:|---|---|
| **A.** 1 cell, and 1 more for each thing that the job really holds | 113 | true to what happens; a first version is built and tested | you learn the number only by running the program |
| **B.** 1 cell, and 1 more for each thing that it could ever hold | 182 | the cost of a job can be read from the program without running it | you pay for things that never happen |
| **C.** 1 cell, whatever it holds | 39 | simplest | holding a thousand things costs a waiting job no more than holding none |

*My choice: A.*

## 2. When does a job's room on the desk become free again?

*Example:* two jobs take turns. Each does a little, and the last thing it does is to start the other one. Then it has nothing left to do. Is it over, or does it still wait?

| Answer | Desk for 100 turns | for 400 turns | For | Against |
|---|---:|---:|---|---|
| **A.** It still waits. Its room becomes free only when the job that it started is over too | 879 | 4,295 | simplest; a first version is built and tested | the longer such a program runs, the larger the desk it needs |
| **B.** It is over, and its room is free at once. All else is as in A | 15 | 19 | such a program can take very many turns on a small desk. It never needs more than A | **not built yet.** It looks like a small change. The two numbers come from a small test model |
| **C.** It still waits, but each single thing is cleared away as soon as no later step can use it | 105 | 405 | jobs that take turns are a special case. In most runs of our own programs C needs the least: the program of question 1 needs 45, but 113 with A and also with B | not built, more work than B, and hard for a person to check |

*My choice: B.* If you choose B, we could still build A first and change to B in a later edition. That is safe, since B never needs a larger desk than A, but we would do the testing twice.

## 3. How is a result with repeated parts written down?

*Example:* start with 7. Make a list with two entries, both 7. Then a list with two entries, both the list before. Do this 18 times in all. On the desk each list lies only once: 18 lists with 3 cells each, and 1 cell for the job, are 55. (The 7 was given at the start, so it costs nothing.) But whoever writes the result in full writes the 7 more than 260,000 times.

| Answer | Length of the result | For | Against |
|---|---:|---|---|
| **A.** Each part is written once and gets a number. After that only its number is written | 319 characters | a small program can't fill a disk with its result | short results get longer: a plain "yes" takes 37 characters in place of 13 |
| **B.** In full, as you decided for edition 3 | 1,048,573 characters | easy to read | the result can be far larger than the desk |

*My choice: A,* only for the edition that brings this limit. Edition 3 keeps your decision.
