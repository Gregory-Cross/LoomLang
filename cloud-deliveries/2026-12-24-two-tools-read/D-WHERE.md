# D. The place and the sentence

`contrib/text-checker` is right: nothing under `compiler/` leans on it, and `contrib/record-diff` is there already. The owner decides.

**Is the sentence true?** Yes, each part. **Does a user understand what a yes doesn't mean?** Not the main thing: that it speaks of **one start**. "The whole record that the run must print" sounds like "the program was compiled right". An arm that this start doesn't take may keep its value in a wrong cell, and the yes stays (tried: two of the neighbours). Nor does it say that the file never compares with the evaluator.

PROPOSED, in place of it:

> Give it the C text that the compiler of edition 3 wrote for a program without rules, and one start that the evaluator admits for the same observer. A yes prints the record that this text must print for this start, if the runtime, the C compiler and the machine do what the file assumes. It doesn't say that the text is right for another start, nor that the record is the evaluator's: compare the two. A no only says that the file can't tell. It is not proved, and nothing relies on it.

**The line about the runtime.** WHERE.md proposes to write down the Git name of `compiler/m2/runtime`, `beb58f4`, and to test it. Edition 4 changes that folder to `a4531a7`, so the test would go red on the day edition 4 goes in. SOURCE: with that runtime the checker was right in 726 of 726 runs of edition 3. So write down both names, or put the line in after edition 4.
