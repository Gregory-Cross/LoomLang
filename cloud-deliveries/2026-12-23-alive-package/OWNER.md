# Four questions about the limit on what is alive

A program computes with values: numbers, lists, yes or no. While it runs, some of them are still needed and some are done with. The new limit says how much may be there **at the same time**. It counts in cells: one cell for each binary digit of a number, one for each entry of a list, and a few for calls that aren't finished. Everything else about it is on a page of its own. These four things only you can decide.

The numbers come from programs in `examples/`. Program 8 checks a proof that a number is prime. Program 9 checks a shortest walk through a graph, 10 the smallest solution of an equation, 12 a polynomial.

## 1. What does an unfinished call count?

Program 8 calls a helper, which calls a helper, and so on, eight deep. Each caller waits with a few things in hand.

| Answer | Program 8 needs | Program 9 | What it means |
|---|---:|---:|---|
| **A.** 1 for the call, and 1 for each thing it really holds while it waits | 113 | 77 | the number is what happened in the run |
| **B.** the most that its text could ever hold, whether it happens or not (the proposal in the design) | 182 | 122 | a program that builds nothing pays for a branch that it never takes |
| **C.** 1 for the call, nothing for what it holds | 39 | 18 | things in hand are free, so the limit says little about memory |

*Lean:* **A.**
*Changing it later:* from B to A stops no program that fitted. From A to B stops some. Either change needs a new edition, and old records keep their old numbers.

## 2. How long does a name hold on to its value?

You write "let a be this list" and use a once, at the start of a long passage. Is the list still there in the rest of the passage?

| Answer | Program 8 | 9 | 10 | 12 |
|---|---:|---:|---:|---:|
| **A.** Yes, to the end of the passage where the name is valid. That is what the evaluator does today | 113 | 77 | 101 | 185 |
| **B.** As A, but if the last thing a passage does is to call something else, it lets go of everything first | 113 | 46 | 58 | 167 |
| **C.** Only until the last place where the name can still be read | 45 | 31 | 37 | 117 |

C needs the least, but a reader of a record must then know from the whole text which names can still be read, and a line in a branch that is never taken can change the number. B needs one sentence and no such knowledge. In 600 drawn programs it never asked more than A or less than C. But it doesn't help programs like 8, whose calls wait, and nobody has built it.

*Lean:* **A now**, and B as the first step if it turns out too strict. Decide again before compiled programs learn the limit, since they would have to let go in other places.
*Changing it later:* from A to B or C stops no program that fitted; it costs a new edition and new work in the evaluator and the compiler. The way back stops programs.

## 3. How is an answer written down?

**This touches a decision of yours.** For edition 3 you decided that an answer is written out in full, and a part that occurs twice is written twice.

Take a pair of 7 and 7, then a pair of that pair twice, and so on. After 18 steps the program held 55 cells, and the last line of its record, the one with the answer, is 126 million signs long. The other way is a numbered list of the parts, each part once: then that line has 7,722 signs. Two equal answers still look alike.

For the programs on the shelf the list is no gain: the answer "yes" of program 8 is 13 signs today and 37 as a list. The gain is that no small run can fill the disk.

- **A.** As a list, in the new edition only. Old records stay as they are, and the web page shows the usual form when it is short.
- **B.** In full, as now. Then the limit doesn't bound the memory of a run, and its page has to say so.

*Lean:* **A.**
*Changing it later:* costs a new edition, and every tool that reads answers must learn the other form. It stops no program.

## 4. May the evaluator of the frozen edition 3 be repaired?

The evaluator keeps a note of every single payment until the run ends, and never looks at any but the last. A loop that never has more than 37 cells alive takes 10 MB after 1,000 turns and 28 MB after 8,000. With the repair it stays at 8 MB, however long it runs. One changed line ends this. In 1,936 runs no record changes by a byte, and all 13 older sets of tests pass.

- **A.** Yes, for all editions at once. The evaluator's fingerprint changes, so the Windows images must be built and bound again.
- **B.** Only together with the new edition. Until then long runs go on growing.

*Lean:* **B**, since the evaluator is built and bound again anyway for the seven operations and for this limit: take the line along with the next one. No rule of edition 3 changes, but it is your decision whether a frozen edition's tool may.
*Changing it later:* costs nothing but another build.
