# Is division too dear in edition 4?

**Yes. A long division costs about three times what it has to.** Edition 4 isn't frozen yet, so this can still be put right.

**What a price is.** Loom counts steps on single binary digits, like the strokes in a sum on paper. Whoever runs a program sets a budget of steps, and the program stops when it is used up. A price doesn't say how long a computer takes. It decides which programs fit into a budget.

**What is wrong.** The rules let the machine divide as we do at school: move the number along, compare, and subtract if it fits. Three walks over the digits for each digit of the answer. One walk is enough: subtract always, and if that was too much, add at the next digit instead. It is an old and well-known way. I proved it for all numbers and let a program take every single step, 1.7 million times.

There is a second waste. The machine works out each long product and each long division twice: once to see how long the answer is, and once more to write it down. It could keep the digits from the first time.

**What we would pay for ever if we change nothing**

| | Steps today | One walk | Also nothing twice |
|---|---:|---:|---:|
| 200 digits divided by 100 digits | 62,498 | 21,694 | 11,493 |
| a power modulo a number of 256 digits, as in cryptography (three runs) | 113 million | 57 million | 29 million |
| checking a small proof with numbers like 0, 1 and 2 | 58,100 | 57,200 | 57,100 |

So programs with long numbers would need up to four times the budget, and small ones notice nothing. A later edition could be cheaper. But then there are two price lists for the same thing, and every program that runs Loom has to know both for ever.

**What the change costs.** The new pages, the programs and the tests are made and lie beside this page; [REPORT.md](REPORT.md) says how far each of them is. What is left is work for others: somebody else must read the changes, and the tests on Windows must run, which edition 4 needs anyway. My estimate is **one to two days more** until the freeze. You decided on 22 December that a division costs what an earlier report counted. That decision would be replaced.

**What speaks against it.** The draft is right, and it has been read and tested with great care. Any change opens some of that again. With the second part, a product needs a little more room while it works, so a run can stop for lack of memory where it didn't before.

**My advice: change both now,** and leave the other ideas of the outside reader for later, but for a small one about shifting zero, which can come along.

**One question.** Shall edition 4 wait one to two days, so that division takes one walk in place of three and no product or division is worked out twice?
