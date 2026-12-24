# The program that reads your file, and what is proved about it

You write a program and its input into a file. Before anything runs, another program must read this file: is it well formed, which definition calls which, is every name declared? For edition 4 there are two such readers, written separately. One belongs to the evaluator, which you use. The other is written in Lean, a program that checks proofs, and the theorems about the shelf's programs begin where this second reader ends.

**Does it always come to an end?** A reader calls itself: an array in an array in an array. Lean accepts such a function as a mathematical object only if it can see that the calls end. The old text avoided the question with the word `partial`. That means: run it, but nothing can be proved about it. The new one says for each of its nine functions how often it may call itself. For a file with n letters that is 2n + 4 for the part that reads letters.

**Is the number always large enough?** If it weren't, a right file could be refused, or worse, a name could silently go missing. So it is proved, for every file: the limit is never reached, and each function does exactly what its text says, as if there were no limit.

**What does that not mean?**

- That the two readers agree. That is tested, on 1678 files of the project, 500 drawn ones and 500 damaged ones: same result, same refusal.
- That the old text and the new one agree as programs. This is tested on the same files. Lean knows nothing of the old one, so it can't be proved.
- That reading is quick. It takes about as long as before.
- That your program is right. The reader only finds out what you wrote.

Nothing changes for you: no price, no rule and no message.
