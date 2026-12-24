# The program that reads your file, and what is proved about it

You write a program and its input into a file. Before anything runs, another program must read this file: is it well formed, which definition calls which, is every name declared? For edition 4 there are two such readers, written separately. One belongs to the evaluator, which you use. The other is written in Lean, a program that checks proofs, and the theorems about the shelf's programs speak of a program as this second reader understands it. The reader that runs with your program is the first.

**Does the Lean reader always come to an end?** It was rewritten so that Lean can see it. A reader calls itself: an array in an array in an array. Lean accepts such a function as a mathematical object only if it can see that the calls end. The old text avoided the question with the word `partial`. That means: run it, but nothing can be proved about it. The new one says for each of its nine functions how often it may call itself. For a file with n letters that is 2n + 4 for the part that reads letters.

**Is the number always large enough?** If it weren't, a right file could be refused, or worse, a name could silently go missing. So it is proved, for every file: the limit is never reached, and each function does exactly what its text says, as if there were no limit.

**What does that not mean?**

- That the reader reads *rightly*. Proved is that the limits change nothing, not that the text says what the rules say. That the evaluator's reader and the Lean reader agree is tested on the project's sets of files.
- That the old Lean reader and the new one agree. This is tested too, on 1678 files of the project, 500 made at random and 500 damaged: same result, same refusal. Lean knows nothing of the old one, so it can't be proved.
- That reading is quick. It takes about as long as before.
- That your program is right. The reader only finds out what you wrote.

No price and no rule changes, and the evaluator isn't touched. On all files tried, the messages of the Lean reader stayed the same.
