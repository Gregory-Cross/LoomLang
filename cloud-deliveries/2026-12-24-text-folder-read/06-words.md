# 6. The words

Written 2026-12-25T04:00Z. Two subagents that knew nothing of Loom and had no files read one version each. They are language models, no visitors.

**The delivered sentence can be taken for more than it is.** After it and the row for the front page the first reader

- took "payments" for money, then for "some costed step"; without help would not have seen that a multiplication is one;
- could not tell whether a printed result is right, and leaned to yes;
- "silently assumed" that the checker reads the program file rightly: the sentence doesn't say that this isn't proved;
- could not tell whether all programs were checked or a few;
- read "supposition" as weaker than "assumption", and "the check of this folder" as checking the folder.

It did not believe that the compiler is proved, or that a run always ends.

**The new sentence** (patch 04, top of the README; it takes the place of the one in 04-sentence.md):

> Loom compiles a program to a C file, *the text*. A separate checker can say yes to one such file. If it says yes, and a run of this file ends with exit code 0 and a last line of the kind `public-projection`, then the run made the steps that the language prescribes for this program, in that order and at those prices, and ended with the value, or the stop, that it prescribes. This is proved in Lean, for programs that the language admits, from 29 stated assumptions about the C compiler and about Loom's C library, *the runtime*. The assumptions are tested by the authors, not proved. One of them is that each single step, for example a multiplication, gives the right value.
>
> **Not covered:** the compiler as a whole (each file is checked by itself), the executable (that it does what the C file says is one of the assumptions), whether your program file was read rightly, whether a run ends at all, any run that ends otherwise, and whether your program does what you want.

The second reader answered no, for the right reason, to all nine: compiler proved, always right, right without a condition, arithmetic proved, all programs checked, always ends, does what I meant, file read rightly, executable verified. It stumbled over "a run of this file" beside "the executable"; the bracket behind that word is my answer, read by nobody since.

## The page 04-sentence.md

| Its words | Verdict |
|---|---|
| "You need not believe the emitter" | was too strong for the delivered check, which took two kinds of text that the emitter doesn't write and C reads otherwise ([02](02-suppositions.md)). Right with patch 02, for the numbers and names that `sound` and `plain` look at |
| "20,000 random runs and 223,000 checks .. found no breach" | right, and to be read with care: all of them ran texts of the emitter |
| "nearly done: a neighbour has proved another reader" | too hopeful: that proof isn't in the whole list, and the bridge for every document is open |
| "4 about C: the lines run in their order, functions are called and return" | leaves out that the order itself, with the loop of a driver, stands in a definition. Said in the README now |
| "What it doesn't say" | right. It lacks: the value is right only if each step is |

"Payment", "text" and "supposition" stay as words inside the folder, where the README explains them; the top uses "step", "C file" and "assumption".
