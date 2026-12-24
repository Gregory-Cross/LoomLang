# One hour about fast programs

*Proposed; you decide. Measured on 24 December 2026 on one Linux computer.*

A **step** is one small act of a program: read a number, add two, call a part of the program. The rules of Loom give each step a **price**, a whole number that grows with the length of the numbers; it is no time and no money. A run ends with an answer, its total price, and the **step list**, about one line for each step.

The **slow way** follows the rules literally; it is our yardstick. The **fast way** translates the program into C, a common programming language, and then into a file that the computer runs by itself.

*Example:* we give a program a graph on 42 points, known since 1989, and it checks that no five points are all joined and no five all apart. So the Ramsey number R(5, 5) is at least 43. The program searches all choices of points; it doesn't find the graph. That took 2.6 million lines of step list.

| | Time | Step list |
|---|---:|---:|
| slow way | 166 s | 6.5 GB |
| fast way | 47 s | the same 6.5 GB |
| fast way in a trial, without the list | **0.9 s** | none; same answer, same price |

Loom has versions. Version 3 is fixed. Version 4 adds products, division (7 divided by 0 gives quotient 0 and remainder 7, as you decided) and more; it will be fixed before our hour. It isn't settled whether negative numbers or a limit on memory come in a version 5.

## Ten questions

**1. What does the fast way give me?** The same answer, price and list, 3 to 7 times sooner with small numbers and 43 times for one with 100 digits. Making the file takes about a second first, so for one short run it doesn't pay.

**2. Which programs can take it?** 18 of the 20 in our collection. The other two contain a definition by cases that may leave a case out (a function that isn't defined everywhere). That addition is written, and two others have read it. With it all 20 work.

**3. Is it really the same?** For 884 inputs the lists agreed, character by character. That is on Linux. On Windows only simple programs of version 1 have been tested in a way that was written down and counted.

**4. Where does the time go?** In five test programs 97 % went into writing the list. The trial without it gave the same answer and price for 863 inputs.

**5. How does that compare with ordinary programs?** Without the list, the bare computing is still 25 to 170 times slower than the same method in Python: at each step the program also works out the price, checks the allowance and keeps account of who still needs which value. The graph above is done in a second all the same. Your written rule is that speed isn't the aim.

**6. What do I lose without the list?** Nobody can see where the price came from or compare the run step by step. The same program and input always give the same list, so it can be made later, at the full cost in time. If only the disk is the trouble, there is a middle way: packed like a ZIP file, the lists shrink to a tenth or less.

**7. What must I believe if a fast program prints an answer?**
- The program does what its page says: proved for 18 of the 20, by the rules as we wrote them into a proof checker.
- The translation into C is right. For version 3 this is partly proved. A small program, itself proved, checks each translated text. It accepts 9 of the first 14 programs; the other five have definitions by cases, which the proof doesn't cover yet. Nobody but its author has read it. For version 4 nothing is proved, only compared.
- The C library beneath, which makes the numbers, prices and lists: only tried.
- The program that turns C into machine instructions, and the computer: believed. Six of the former, from two makers, agree.

For one run you can avoid the last three points: let the slow way run too and compare. Then you believe the slow way and its own translator instead, which are tried as well, not proved.

**8. Which one piece of work would let me believe more?** That proof, finished for version 4: about 2,000 to 2,500 more lines; 4,400 exist. A change of the language later means proving the changed part anew.

**9. Which steps can't be taken back?** Mainly one: if the *language* limits how much a program may hold in memory at one time. Then the moment when something is let go becomes part of the meaning, and every later speed-up must respect it. What −7 divided by 0 gives, once there are negative numbers, is also hard to change.

**10. What should we stop?** Three things that nobody would miss: the first attempt at a translator (12,600 lines; nothing that makes fast programs uses them); repeating the tests of the second attempt (today's is the third); repairs for versions 1 and 2, which cost three changes on 23 December alone. The proof is about version 3 and isn't touched. A fourth is yours: name Linux the first system, and check the finished files on Windows only when a version is fixed.

## Three orders

*A session is one piece of work by one of our AI agents; so far each took from half an hour to an hour and a half. The numbers of sessions are estimates from similar work.*

| | In this order | Right for somebody who |
|---|---|---|
| **A. Reach** | 1. the two missing programs: written, to be put in · 2. a page that lets readers of our public site make fast programs on Linux: written · 3. a way to run without the list; with it stays normal: 2 to 4 sessions · 4. a program may call itself inside itself more often than today, when 600 to 2,600 times is the most: 2 · 5. less waste in the fast way: 1 or 2 | wants to search for new mathematics now |
| **B. Certainty** | 1. somebody else reads the proof: 1 · 2. finish it for version 4: 3 to 5 · 3. the two missing programs · 4. then the C library: nobody can say | wants to show an answer to a stranger and say exactly why it can be believed |
| **C. Language** | 1. negative numbers: five choices of yours, then 8 or more · 2. the memory limit: five choices, then about 5 · 3. then A or B for version 5 | can't yet write the mathematics they want in Loom |

**My lean: A, with the first step of B beside it.** A run without the list says so, and one command makes the list later. Before B's second step, settle C's choices on paper, so that nobody proves what you then change. All this together is days of work, not months; what is scarce is your decisions.

**The best argument against it:** what sets Loom apart is that every answer comes with all its steps. Without them it is one more programming language, and a slow one. If most people use only that, we have given away the point. I have no full answer. The rule that the list stays normal helps only as long as people follow it.

**The question that settles it:** which problem would you try next month? If its run is too long today, A. If it can't be written, C. If the answer must convince a stranger, B.

*Behind this page: [MEASURED.md](MEASURED.md), [TRUST.md](TRUST.md), [NEXT.md](NEXT.md).*
