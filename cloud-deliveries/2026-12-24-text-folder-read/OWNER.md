# For the owner

**What the theorem gives.** Loom's compiler turns a program into a file of C. Now a second, separate checker can look at one such file. If it says yes, and the file, built and run, ends normally, then the run did what the language prescribes: the same steps, in the same order, at the same prices, with the prescribed value or stop at the end. That is proved in Lean. You need not trust the compiler for it, since each file is judged by itself. Definitions, calls, choices, `let` and rules are covered.

**What it doesn't give.** It stands on 29 assumptions about the C compiler and our C library. They are tested, not proved. The biggest is that each single step is right, a multiplication for example. So it proves the order and the choice of the steps, not the arithmetic. It says nothing about a run that breaks off, nothing about whether a program does what its author meant, and the reading of the program file is compared, not proved. Definitions by rules that may match nothing are not covered yet.

**What I found.** For two kinds of C file the checker said yes though the assumptions are false for them: one that declares a choice twice, one with an absurdly large array. Our compiler never writes either, so no result of yours is touched. But the promise is that one needn't trust the compiler, so the checker must refuse them. Now it does; the proofs didn't change. The public sentence was too easily misread, so I wrote a new one, with a line on what isn't covered. A reader who knew nothing of Loom then judged nine out of nine rightly.

**Where it stands.** Everything was built and checked from nothing on Linux. On Windows nothing was run yet. No person has read it: author and readers are all language models.

**One question: may the folder `reference/lean/E4-text` go into the main branch, after the whole list, with my five patches behind it, and with one sentence on the front page?** My lean: yes, once the check has passed on your PC. No edition, no compiler file and no older proof changes, and it can be taken out again as easily.
