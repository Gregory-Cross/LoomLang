# For the owner: how the next edition writes down an answer

**The question.** Today an answer is written out in full, each part as often as it occurs. Should the next edition write a table instead, in which each different part stands once?

**Example.** The answer ⟨⟨1,2⟩,⟨1,2⟩⟩ as a table:
`["A1",[],[["n","1"],["n","2"],["t",[0,1]],["t",[2,2]]],[3]]`
Row 0 is 1, row 1 is 2, row 2 is the pair of rows 0 and 1, row 3 is the pair of row 2 with itself. The answer is row 3.
A pair doubled 14 times costs 100 work and 42 construction. Its last line has 7.9 million bytes today. The table has 203. Doubled 40 times, the run can't be finished today at all.

**What I checked.** Equal answers give the same table, different answers different ones. Its length is bounded by the start and the price *together*; the price alone is not enough, since a program can hand back a large start for a price of 2.

**To decide**
1. **Table or text?** My lean: the table, always, in the next edition. A program for reading shows the text when it is short. The study's author would rather offer the table as a choice beside the text.
2. **The list of reads.** Beside the answer stands a list of every read made in printing it. It is 98 % of the line above and explodes in the same way. My lean: list each part held in memory once. **Without this, decision 1 gains almost nothing.**
3. **Who pays?** My lean: nobody. The table is made after the last paid step, so no price and no stop changes. Its working space gets a line of its own in the memory bound.

**The best argument against.** Most answers are small, and there the table is longer and harder to read: 0 becomes 26 characters. The table could also come later as an addition, and no old record would become wrong.

**What a later change costs.** Before the freeze: one new writer each in the reference evaluator and the compiled runtime, a reader, and new last lines for the kept runs. After it: one more edition, and every reader must know both forms for good. Until then, runs with large shared answers can't be finished.

**The other three, no decision needed for the next edition**
- *A table made by a rule (0392):* prepares whether a program may build a row whose length is known only when it runs. Edition 3 can't. One price must be put right first.
- *A loop that carries a value (0396):* prepares whether this and 0392 become one form. My lean is yes, and no loop with a condition.
- *Integers with a sign (0395):* prepares a library, not a change of the language. Your rule needs one clause for clarity: −7 divided by 0 gives (0, −7), so "never negative" holds only for divisors other than zero.
