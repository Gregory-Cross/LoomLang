# 3. When edition 3 grows

**Before:** a new file in edition 3 broke check 6 by its digest, and a new program broke the audit by its count.

**Now** check 6 finds out by itself which files of edition 3 this folder reads: what a `borrow` names, what is imported, and the tools and lists that its checks use. That is 43 of 53. These must be the pinned ones, byte for byte. The three lists of documents may grow at their end. Everything else may change, and the check says what did. `checks/edition3.txt` has a line for each file.

New is check 8, `checks/Beside.lean`. It lists the theorems of edition 3 that stand here in other words (22) or not at all (0), and what is new since `checks/beside.txt` was written. The other 484 say the same.

**Tried with the real case.** PELL.patch of dot/0504 on top of this text ([logs/pell.txt](logs/pell.txt)): all checks pass. Check 6 names `LoomE3/Programs/Pell.lean` as new and without a counterpart, and the four changed files. Check 8 names its 30 theorems, `Pell.firstHit_minimal` among them. I haven't seen the two sentences that will be corrected at the install. None of the five files of that patch is read here, so they change nothing.

**Tried with a made-up case,** which `faults.py` plants each time: a file, a theorem and a program that are new. Three names, all three said, all checks pass.

**What still breaks on purpose:** a change in a file that is borrowed, also if only a theorem is added to it. The text here follows such a file, so somebody has to look.

## What each check leaves out, and says

| Check | Says |
|---|---|
| 3, inside the build (`Real.lean`) | the 28 types whose printing isn't compared; 68 constants that Lean makes and nothing here uses, by kinds |
| 3, audit | documents of edition 3 without a program here |
| 6 | the files that aren't read, by name |
| 7 | 3,483 theorems that Lean makes itself, by the ends of their names. What decides is whether a theorem has a place in a file, no longer its name |
| 8 | theorems in other words, without a counterpart, and new ones |
| 1, 2, 9 | without the page of edition 4 they fail and say where to get it |
