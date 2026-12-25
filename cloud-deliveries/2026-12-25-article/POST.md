# For a forum

## The post

Loom is a small, unfinished programming language in which almost every operation has a price. A run gets an allowance. It finishes, or it stops and says that it ran out, which is never the same as "no".

For its smallest example, a program that adds 2, the price is proved for every input. From 2 upwards it is 4 · (a + p + 2), where a is the number of binary digits of the input and p that of 2a + 8. You can check it by hand: adding 2 to 3 costs 32, and with 31 there is no answer. The proof is about the written rules. The software is only tested.

AI agents did nearly all of the work, under one person's direction. The project looked for a mathematical job that needs the language and has found none so far. One of its checkers was written again in the proof assistant Lean alone, and that did the job too.

The article says what went wrong, and what to do first: one real job with existing tools. It tells how a stranger tested the manual by building from it and writing down every place where they had to choose.

## Three titles

1. A programming language with a price list, and no job for it
2. "Ran out" is not "no"
3. We built the language first and looked for a job afterwards
