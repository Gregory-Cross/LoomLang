# The limit on what a program holds: three questions

**What it is for.** Loom already limits how much a program may do (work) and how much it may build (construction). Both only grow. The new limit is about one moment: how much of what the program built is it still holding?

**Think of a desk.** You may use a thousand sheets in a day, and yet never have more than ten on the desk, if you throw each away when you're done with it. The new limit is the size of the desk. A program that would put down one sheet too many stops there and says so. We count in cells: one digit of a number (written in 0s and 1s) is a cell, one entry of a list is a cell.

**What it doesn't promise.** It is not a limit in megabytes. The papers you were handed at the start, and the diary of everything the program did, don't lie on the desk. A program that only hands back what it was given needs 1 cell, even if that was a million digits long.

## 1. What does unfinished business cost?

A program often stops in the middle of one job to do another first. The unfinished job waits, with some things in hand.

*Example:* the program in our collection that checks a proof about a prime number has jobs waiting inside jobs.

| Answer | It needs | For and against |
|---|---:|---|
| **A.** 1 for each waiting job, and 1 for each thing it really has in hand | 113 | says what happened in this run. **My lean** |
| **B.** the most it could ever have in hand, going by its text (the design's first proposal) | 182 | can be read off the text beforehand, but charges for things that never happen |
| **C.** 1 for each waiting job, nothing for what it has in hand | 39 | simplest, but someone waiting with a thousand things looks like someone waiting with none |

## 2. When does the program put something down?

*Example:* two jobs take turns, each handing over to the other as the very last thing it does. Below, 100 turns and 400 turns.

| Answer | 100 turns | 400 turns | For and against |
|---|---:|---:|---|
| **A.** When the job that uses it is over. A job that has handed over still counts as waiting | 879 | 4,295 | simplest, built and tested. But the longer such a program runs, the more it needs, though nobody is really waiting |
| **B.** As A, but handing over as the last act ends a job, and it puts everything down | 15 | 19 | such programs can run as long as they like. Not built yet. **My lean** |
| **C.** As soon as it can't be needed any more | 105 | 405 | often needs least, but not here. Nobody can follow the count without studying the whole program |

Going from A to B later stops no program that ran before, but it costs a new edition.

## 3. How is an answer with repeated parts written down?

*Example:* make a pair of 7 and 7, then a pair of that pair twice, and so on, 18 times. The program holds almost nothing.

| Answer | Length | For and against |
|---|---:|---|
| **A.** As a list of parts, each part once | 319 characters | a small program can't fill the disk with its answer. **My lean** |
| **B.** In full, as you decided for edition 3 | 1,048,573 characters | easier to read when it is short |

A would hold for the new edition only. Edition 3 stays as it is.

**If you have no strong view: 1 A, 2 B, 3 A.**
