# Program 13 with a whole row as one number

PROPOSED: a program, measured, without a theorem. [program.json](program.json) is made by [make.py](make.py).

**What it does.** The input is ⟨n, G, d⟩, the question of program 13 with rows of bits as before, and **no certificate**. The program checks the shape with the definitions of the shelf's program, turns each row into one number, and goes through all sums of rows. Each row that is added is one exclusive or, whatever n is: 2^m − 1 in all for m rows. For the number of ones it takes the last one away, x and (x − 1), at most d times: enough to see whether there are fewer than d, just d, or more. It has 13 definitions and 230 sites; the shelf's has 38 and 1,200, but answers three other questions too.

**What it costs** (SOURCE, [table.md](table.md), by [measure.py](measure.py) with the evaluator of the eight patches; the turning of bits into numbers is included):

- On the shelf's yes 55 % less work than on edition 3, where the program with one changed definition saves 1.2 %.
- On twelve codes from 72 % less to **45 % more**. It is dear where d is large: taking a one away costs about 8 works for each place, and it is done up to d times for each word. On the code with 64 places and d = 27 it loses. Construction goes up earlier, from 16 places and d = 5 on.
- Not in these numbers: the old certificate has all 2^m words, and somebody must have made them.

**The answers** agree with counting on 644 questions, 116 of them a yes; wrong shapes get no yes.

**What a proof would need**

| Step | At hand? |
|---|---|
| the shape: rows of n bits | yes, the proof of the shelf's `matrix` |
| `pack`: bit n − 1 − i of the number is place i of the row, and nothing beyond | new, an induction on i |
| the exclusive or of two such numbers is the sum of the rows, place by place, mod 2 | Lean's `Nat.testBit_xor`, and one line on bits |
| x and (x − 1) has one 1 less than x, for x > 0 | new; an induction on the digits. The only step of number theory |
| `ones`: 0, 2, or as before, if a word ≠ 0 has fewer than d ones, just d, or more | new, an induction on d |
| `span`: all sums of rows are met | new, an induction on the rows left; the definition `part` for a choice among the first rows is there, but the order is the other way round |
| from numbers of ones to the least distance | yes, `least_of_ones` |

INFERENCE: about as long as the present proof without its part on the list of words. **It could say more**: this program finds out by itself, so on an input of the right shape a no would mean that d is *not* the least distance. The present program can't say that, since its certificate may be at fault.

**Two ways on, not tried** (PROPOSED). For long rows: count the ones by a table of 16 entries for four places at a time. For many rows: one number for each *place*, with a bit for each of the 2^m words, so that one exclusive or treats all words at once.
