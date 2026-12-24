# One hour about fast programs

*Everything here is proposed; you decide. Measured on 24 December 2026 on one Linux computer.*

A Loom program can be run in two ways. The **slow way** follows the rules of the language literally; it is our yardstick. The **fast way** first translates the program into C, a common programming language, and from there into a file that the computer runs by itself. Both give the answer, the price, and the **step list**: one line for each step, with what it cost.

## Ten questions

**1. What does the fast way give me?** The same answer, price and step list, sooner: 3 to 7 times sooner with small numbers, 43 times for a proof that a number of 100 digits is prime (0.14 seconds instead of 6).

**2. Which programs can take it?** Of the 20 programs in our collection, 18. The other two can end with "no rule fits", which the translation doesn't know yet. That addition is written and was checked by two readers; with it all 20 work. Making the fast file takes about a second.

**3. Is it really the same?** We compared 884 runs, character by character: no difference. That is on Linux. On Windows only sums, calls and named values have been counted properly; for the present language there is no counted run.

**4. Where does the time go?** 97 % goes into writing the step list. In a trial I left it out and kept answer and price: the five test programs then took 4 to 21 thousandths of a second instead of 135 to 1,200. In a program that calls itself, the list also grows with the square of the nesting: 1 gigabyte at depth 800.

**5. How does that compare with ordinary programs?** With the list left out, a small task takes no longer than starting Python does. The bare computing is still 25 to 170 times slower than the same method in Python. Loom will not win that race, and you have decided that it needn't.

**6. What do I lose without the step list?** Nobody can look up where the price came from. But nothing is lost for good: the same program with the same input always gives the same list, so anybody who doubts can ask for it later.

**7. If a fast program prints an answer, what must I believe?** Five things. (a) The program does what we say: proved for most of the collection. (b) The translation into C is right: proved today for each translated program that a small checker accepts. That covers nine of the first fourteen programs, for last year's rules so to speak: the previous version of the language, and nobody but the author has read this proof. (c) A fixed C library that does the arithmetic, the prices and the list is right: only tried. (d) The program that turns C into machine instructions is right: believed; six versions of it agree. (e) The computer works. For a single run you can skip b, c and d by running the slow way too and comparing.

**8. Which one piece of work would let me believe more?** Finishing (b) for the coming version of the language. It takes some 2,000 to 2,500 more lines of proof; 4,400 exist, written in one day. Proving (c) would give still more, but nobody can say yet how much work it is.

**9. Which steps can't be taken back?** Mainly one: a limit on how much a program may hold in memory at one time, if the *language* fixes it. Then the moment when something is thrown away becomes part of the meaning, and later speed-ups must respect it. Negative numbers also need choices that are hard to undo, such as what −7 divided by 0 gives.

**10. What should we stop?** Three things that nobody would miss: the first attempt at a translator (12,600 lines that nothing uses), repeating the tests of the second attempt, and repairs for the two oldest versions of the language. A fourth is yours to decide: the long checks of each finished Windows file, if Linux may come first.

## Three orders

| | In this order | Right for somebody who |
|---|---|---|
| **A. Reach** | 1. the two missing programs · 2. let visitors use the fast way on Linux · 3. step list only when asked for · 4. deep nesting without a fixed limit · 5. less waste in the fast way | wants to search for new mathematics now, and is stopped by time or by full disks |
| **B. Certainty** | 1. somebody else reads the proof of (b) · 2. finish it for the coming version · 3. the two missing programs · 4. then the library (c) | wants to show an answer to a stranger and say exactly why it can be believed |
| **C. Language** | 1. negative numbers · 2. the memory limit · 3. then A or B for the language that comes out | feels that the language isn't yet the one in which the mathematics should be written |

**My lean: A,** and at the same time the first step of B, which is a few hours of reading. The aim is new mathematics, and today the step list decides which searches are possible. The steps of A are small, two are nearly done, and none closes a door.

**The best argument against it:** what sets Loom apart is that each answer comes with all its steps. Without them it is one more programming language, and a slow one. If most people end up using only that, we have given away the point for a speed that was never the aim.

**The question that settles it:** can you name a problem that you would try next month, if a run could take a million steps without filling the disk? If yes, A. If none comes to mind, B.

*Behind this page: [MEASURED.md](MEASURED.md), [TRUST.md](TRUST.md), [NEXT.md](NEXT.md).*
