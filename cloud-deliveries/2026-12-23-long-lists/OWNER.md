# For the owner, on one page

**The question.** Certificates bring long tables. In Loom a tuple has as many members as the program writes down, and anything longer is a chain of pairs, where the k-th place is k steps away. Does Loom need more?

**What I measured.** Four small programs in edition 3. Adding up a list, turning it round and sorting are fine: twice as many numbers cost about twice as much, plus a little. Only one thing is bad: a table that keeps changing. With a chain, 64 changes and 64 reads cost 323,000 work. With a tree, written in today's Loom, they cost 73,000. That tree is ready for the shelf, as program 14.

**What I would add, if anything.** One operation, `put`: "this table, but with 7 at place 3". It gives a new table; the old one stays as it was. The same 64 changes and reads then cost 15,000.

**The difficulty, and the way round it.** If nobody else looks at the old table, a computer can simply overwrite one place. If somebody does, it must copy everything. A price can't depend on that, since it would differ from one machine to the next. So I took the price of a third way, a tree in which old and new table share nearly everything. It costs a few steps for each binary digit of the place, and it is right whoever is looking. The lucky case pays more than a computer needs, by a factor of about 11 for small tables and 46 for 65,000 places. No rule can avoid being unfair somewhere; this one is never too cheap, and never unfair by more than that.

**What was built.** The page with the rules, the change to the reference evaluator, and a second evaluator by an agent that had only the pages. The numbers are in the report. Nothing in edition 3 changes, and all older tests give the same bytes.

**What stands in the way first.** Two other limits will stop a certificate with a hundred thousand numbers before this one does:

1. The evaluator refuses an input with more than 100,000 values in it.
2. The record takes about 64,000 bytes for each number that is merely listed and added up. For a hundred thousand numbers that is more than 6 gigabytes.

**My advice.** Take the tree onto the shelf now. Decide on the two limits next. Keep `put` as a worked-out proposal, and take it into an edition when a real certificate program needs a table that changes. The checkers on the shelf today don't.

**What I need from you.** Nothing at once. When the next edition is planned: whether `put` goes in, and whether the limit of 100,000 stays.
