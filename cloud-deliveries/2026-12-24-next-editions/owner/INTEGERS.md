# For the owner: negative numbers

**What you get.** Numbers …, −2, −1, 0, 1, 2, … with sum, difference, product, comparison and division. Today a program must carry a sign beside each number and distinguish cases by hand. The check "is g the greatest common divisor?" shrinks from 8 lines to 6.

**What you don't get.** Speed. Adding 3 and 4 costs 43 with the small program we already have, and 68 with the draft's built-in step. That can be mended: with the sign stored beside the number at no charge, 3 + 4 could cost what it costs without signs.

**Settled by you already:** numbers in two rows, 0, 1, 2, … and −1, −2, −3, …; a remainder is never negative. So 7 = (−2)·(−3) + 1 and −7 = 2·(−4) + 1.

## Yours to choose

**1. Is 5 one number or two?** Is the 5 one counts with the same as the 5 in −5 … 5?
- *Two* (the draft): the sum −2 + 1 + 4 divided by the length of the list, 3, gives no answer until the length is converted by hand.
- *One*: it gives 1. But if a difference turns negative by oversight, the mistake shows later.

My lean: **one**, as in mathematics. If wrong: separating them later breaks programs that work. Joining them later only gives answers where there were none. If you are in doubt, that speaks for two.

**2. What is −7 divided by 0?** For counting numbers you have decided that 7 divided by 0 gives quotient 0 and remainder 7.
- *The same*, (0, −7): then x = y·q + r holds always, and "does 0 divide 7?" is answered rightly. But the remainder is negative, against your sentence, and the mean of an empty list is 0 without a warning.
- *No answer*, the one we also give for nonsense, such as 5 plus a list (the draft's lean).
- *An answer of its own*, "undefined" (the design's proposal; the draft hasn't worked it out).

My lean: **the same**, and your sentence gets the addition "when dividing by a number other than 0". The proof assistant Rocq computes the same. If wrong: a frozen division keeps its answer. A second one with another name would have to stand beside it.

**3. Does the sign cost something?** 5 has three digits. Is −5 to cost three or four, and +5?

My lean: **nothing**, like the mark that says "this is a number". Else every sum of ordinary numbers gets dearer. If wrong: every price of the edition changes.

**4. How is −8 kept?** As a sign and 8 (four digits), or as the eighth of the second row, counted from 0, so 7 (three digits)?

My lean: **sign and 8**. One sees what one reads, and only "minus 0" has to be forbidden. Program 12 of our examples does it the other way, and that works as well. If wrong: the prices of some numbers shift by one.

**5. The digit-by-digit operations for negative numbers.** What is −1 "exclusive or" 255? The draft says −256 and is right by the usual reading.

My lean: **leave them out for now**. No program of ours needs them. If wrong: they come one edition later.

## Before you decide

The results in the draft are right: thirty new questions, answered separately by a reader who had only the two pages, agree wherever the pages say anything. **The prices aren't ready.** Dividing two numbers of 100 digits would cost 42,498, against 885 for the same numbers without signs. The pages also don't say what the old operations do with a negative number.

**My advice:** the limit on what is held first, integers in the edition after it. In the meantime a small library with signs, written in Loom itself, would show which operations people use. It needs no decision and changes nothing that is frozen.
