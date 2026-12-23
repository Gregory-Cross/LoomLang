# Four questions about multiplication, division and bitwise operations

**PROPOSED.** Work is the first allowance of a run, construction the second. Your "value k" decision settles most of question 2 and changes question 4. Questions 1 and 3 are untouched.

**1. How does a record show which digits were read?** Today it has one line for every digit. Multiplying two numbers of 100 binary digits gives 20,000 lines, and from about 170 digits on the record would be too large.

| Choice | Now | Later |
|---|---|---|
| Ranges: "digits 0 to 99 of value 7" | a new line form | short records; they don't say how often a digit was read |
| Ranges, and how often each was read | a little more | the fast program would calculate this number, not observe it |
| One line for each digit, as today | nothing | no multiplication or division of long numbers |

*Recommended: ranges.*

**2. Has zero one fixed name?** Settled for every zero that a run computes: it is value k like any other number. So the draft's advice, one fixed name for all zeros, falls. That a divisor is zero must be seen from a mark made when the number is formed, not from its name. One case is left: n divided by 0 is the pair (0, n), and nobody computed that 0.

| Choice | Now | Later |
|---|---|---|
| It is a standing constant with a fixed name, as "none" is | nothing, the reviewed page says so | one zero in the language that has no number |
| It is formed anew and is value k | the page and its price change (4 units of construction instead of 3) | no exception in the naming |

*Recommended: the standing constant.*

**3. Should division cost less when the numbers have about the same length?** Today's price pays for one round for each digit of the dividend. Only as many are needed as the quotient can have digits.

| Choice | 100 by 100 digits | 200 by 100 digits | Later |
|---|---:|---:|---|
| Today's price | 81,485 | 162,693 | remainders of numbers of similar length stay far too dear |
| The draft's new price | 1,693 | 82,901 | dearer than today for the divisor 1 |
| The exact count (Dot 0293) | 1,490 | 62,498 | never dearer than today |

A change now costs new text on one page and new expected answers. After the freeze it costs a new edition. *Recommended: the exact count, now.*

**4. All seven operations in one edition, or the bitwise ones first?** The bitwise ones no longer wait for the question about zero, only for question 1.

| Choice | Now | Later |
|---|---|---|
| One edition, with the bitwise operations built first | the edition is frozen only when division is finished on paper | one set of files to keep |
| Two editions, bitwise first | sets of vertices as numbers are available sooner | a second freeze, and two sets of files to keep |

*Recommended: one edition.* If you answer 1 to 3 now, division has no open question for you left, and nothing is gained by splitting.
