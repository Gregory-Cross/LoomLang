# Negative numbers: five choices

**PROPOSED.** Nothing here is decided. You have already decided two things: whole numbers are written in two rows, 0, 1, 2, … and −1, −2, −3, …; and a remainder is never negative, so −7 = 3·(−3) + 2.

With my leans, every program that exists keeps its results and its costs. Dividing two numbers of 100 binary digits costs 885, as today, and at most 890 with minus signs.

### 1. Is the 5 we count with the same as the 5 in −5, …, 5?

*Case:* the mean of the list 3, −4, −6 is the sum, −7, divided by the length of the list, 3.
- **The same:** the program gives −3.
- **Two sorts of number:** it gives "no answer" until the writer converts the 3 by hand. In return, a −2 where a count belongs is noticed at once. With one sort, 2^(−2), computed by counting down with today's subtraction, comes out as 2.

**My lean: the same.** *If wrong:* separating them later breaks programs that work. Joining two sorts later breaks almost nothing. If you are in doubt, that speaks for two.

### 2. What is −7 divided by 0?

You decided that 7 divided by 0 gives quotient 0 and remainder 7.
- **The same rule, quotient 0 and remainder −7.** x = 0·q + r stays true, and "0 divides only 0" comes out right. *But:* x+2y = 3, 2x+4y = 6 has many solutions, and Cramer's rule without a test for determinant 0 answers x = 0, y = 0. That is false, and nothing warns.
- **An answer "undefined"** that every later step passes on. No false number. *But:* the search for whole roots of x³−2x²−5x+6 tries −6, …, 6, meets 0, and the right program loses its answer.
- **The program stops there.** No false number and the place is named, but everything found so far is lost. It also goes against your rule that no basic operation fails.

If you answered "the same" to 1, the last two also change what 7 divided by 0 gives in future programs.

**My lean: the same rule**, with your sentence on remainders limited to divisors other than 0. *If wrong:* false quotients go unnoticed in programs that forget the test. A stricter division under a second name can be added later.

### 3. Does today's subtraction stay as it is?

*Case:* today 3 − 5 gives 0.
- **It stays,** and a new operation gives −2.
- **It now gives −2.** One name less, but a program copied from before can change its result without a word, and subtractions get a little dearer.

**My lean: it stays.** *If wrong:* people take the old one by mistake and get 0. A later edition can still drop it.

### 4. Does −8 count as three binary digits or four?

- **Three:** it is the eighth in the row −1, −2, −3, …, so number 7 counted from 0. Sums and divisions then cost the same as without the minus sign.
- **Four:** a sign and 8. That is how one reads it, and −8 costs what 8 costs, but dividing a negative number costs somewhat more, and "minus 0" must be forbidden.

**My lean: three.** *If wrong:* no result changes, but the costs of some numbers do, and with them every stored record that contains one.

### 5. Do the operations on binary digits work below 0?

*Case:* halving −7 by dropping its last binary digit.
- **Yes:** −4, that is −3.5 rounded down.
- **Not yet:** "no answer".

**My lean: yes**, it is worked out. *If wrong:* little. This is the part to leave out if you want less; it can be added later without harm.

---
*Behind this page:* the rules ([PAGE.md](PAGE.md)), each choice worked out ([CHOICES.md](CHOICES.md)), the costs ([PRICES.md](PRICES.md)).
