# Edition 4, for the person who says yes

**What Loom is.** A small language in which every step has an exact price. Each run keeps a full record, line by line, of what it did and what it paid. An *edition* is one fixed version of its rules.

**What edition 4 can do that edition 3 can't.** Edition 3 can add, subtract and compare whole numbers. Edition 4 also multiplies, divides with remainder, shifts a number's binary digits to the left or to the right, and joins two numbers digit by digit in three ways: "and", "or", and "one but not both". The numbers may have any length. Everything from edition 3 stays, with the same prices.

**What it costs.** A program gets two allowances. *Work* pays for steps. *Construction* pays for the size of what is made.

| Example | Answer | Work | Construction |
|---|---|---:|---:|
| 6 times 7 | 42 | 82 | 6 |
| 17 divided by 5 | 3, remainder 2 | 156 | 7 |
| 7 divided by 0 | 0, remainder 7 | 8 | 3 |

For comparison: 6 plus 7 costs 38 work and 4 construction. Dividing by zero is no accident. It has a fixed answer and a price.

**What will be fixed for ever**
- What each of the seven operations answers, also in odd cases such as division by zero.
- Each price. And if a program can pay neither allowance, which of the two the record names: work.
- Every character of the records.
- How a run is judged: right, wrong, or broken off, which means that it ended early because something outside the rules stopped it, such as a lack of memory. A broken-off run never counts as right. If the part of the record that it did write has an error, it counts as wrong.
- The 552 test programs with their expected records.

If a mistake turns up later, it stays in edition 4. Only a new edition can do better.

**What is only a limit of this build.** Our program refuses to form numbers of more than 8,000,000 binary digits. A program that was translated for the computer has a greatest number of unfinished steps that may wait for each other, and it differs from program to program. Each run also has only the memory and time of its computer. These limits can change without a new edition.

**What is still untested**
- **Everything on Windows,** where the real programs are built. All results so far come from Linux. This has to be done before your yes.
- Translated programs aren't part of this yes. Where they finished, they gave the expected records, but nobody claims that they are proved correct.
- Tests show faults and never prove that there are none. Here two programs, written by different authors who didn't see each other's work, gave the same record in more than 50,000 runs.

**What you are asked**
1. Are the sentences on how a broken-off run is judged as you want them? They stand above under "How a run is judged". Your five decisions of 23 December didn't cover them.
2. After the Windows tests: a checking tool lists places in our program that nobody has yet explained line by line. Edition 4 adds to that list. Is the new number acceptable? You will be told it.
3. Then: may edition 4 be frozen?
