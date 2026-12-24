# Reader's report

## A. Sentences read twice or not understood

README.md

1. "If there is such a price, the program returns if and only if the allowance covers it in both parts." — "such a price" points back to a sentence about two allowances returning the same price; I had to work out what "there is" means.
2. "It costs the widths of both numbers and 3 for the pair." — "both numbers" sounds like the two operands; it means quotient and remainder.
3. "So it can depend only on what is stored beside the digits: the width, and a mark that tells the number 0 from the number 1." — "mark" was just defined as "case j of n"; here it is something else.
4. "T, working space: 4 or 8 counters of p digits each, where p is the width of 2(a + b + 2) for most operations." — I don't know what the counters count, when it is 4 and when 8, or what p is for the other operations.
5. "If a ≥ b, a division needs besides a place for b + 1 digits, its *buffer*, in which it keeps the part of x that it is dividing." — "needs besides a place" reads wrongly at first.
6. "| `shr`, shift to the right | ⌊x/2^y⌋ | the width of the result for the least y of width b | b + R; but 1 if b > width(a), for then the result is 0 |" — "least y of width b" needs a moment (it is 0 when b = 1), and "width(a)" is the width of a width.
7. "Before y is read only its width is known." — with no comma it parses first as "before y is read only".
8. "Only the pair is made, since 0 and x are there already, so the construction is 3." — I don't know where a 0 "already" is; also, when a < b the same ⟨0, x⟩ is paid at a + 4.
9. "**If an operand isn't a number,** the operation gives one fixed marked value, called *none*. It makes nothing, so its construction is 0, and its work is 1 and the widths of the operands, where a tuple or a marked value counts 1." (the second sentence) — "1 and the widths" means 1 plus them; and a marked value that is "given" but not "made" took a second reading.
10. "It is enough to write the a digits of x, the digit 0, and the 3 parts of the pair: a + 4 steps, and a + 4 = R." — a pair has two parts; "3" is evidently the pair's construction cost.
11. "**The record of a refused operation is right.**" — right compared with what?
12. "**Two of the step counts** are more than numbers in a table: R + 1 for `and`, `or`, `xor`, and R for the division with a < b." — "more than numbers in a table" is a riddle until the next sentence.
13. "Lean reads them there when it builds this folder and checks them again, under the names of this one (`LoomE4`)." — "under the names of this one" is obscure without Lean.
14. "What stands in full is new or changed." — "stands in full" (as opposed to "borrowed") took a second reading.
15. "python3 -B checks/edition3.py       6  what is read of ../E3 is the text that this one was built on; what is new there is told by name" — three relative clauses with unclear "this one".
16. "If a file changes that this folder reads, check 6 fails and names it; that is so too if only a theorem is added to it." — "a file changes that this folder reads" has to be reassembled.
17. "A slip found in it is mended in the newest edition, by a declaration that stands there in full." — "declaration" is never explained to a non-Lean reader.

THEOREMS.md

18. "Those on runs hold for each fixed interruption too: whoever compares two runs has to fix the same one for both, or none." — read twice; "fix" and "one" are ambiguous.
19. "If it finishes with no allowance, it has no price on this input." — reads first as "it finishes when given no allowance"; means "there is no allowance with which it finishes".
20. "A refused division shows the least and the greatest of these numbers." — could not reconcile with the next sentence (see B2).
21. "**For some left shifts one sees that they can't be paid, without computing the price** (`shl_certified`, `Width`)." — the word order suggests "paid without computing the price".
22. "Most of the 22 suppose that an event makes at most one value, and a division makes three." — sounds as if the theorems here suppose it; it means the edition 3 versions did.
23. "`Edition3/Real.lean` compares the definitions of edition 3 that these theorems speak of with the library of edition 3 itself." — two sets of "definitions of edition 3" are being compared, and it takes a second reading to see which.

## B. Wrong or conflicting statements

1. Theorem 12 assumes "a ≥ b ≥ 2" and then says "If y = 1, the number is always a + 4." A y of width b ≥ 2 is at least 2, so y = 1 cannot occur. The claim is true (q = x, r = 0: 3 + a + 1) but belongs to b = 1, outside the hypothesis.
2. Theorem 12: "A refused division shows the least and the greatest of these numbers", "these numbers" being those that occur. For a = 3, b = 2 the occurring numbers are 5 and 6, so the greatest is 6. The next sentence, and README ("never reaches the upper bound 7"), say that 7 is shown. So what is shown is the bounds max(5, a − b + 4) and a + 4, not the least and greatest occurring numbers.
3. README "The allowance": before an event, both parts are compared, both are taken or "nothing is taken". README "Work": "Work is paid first, before the digits of the operands are read", and the construction of most operations depends on the digits. So either both cannot be compared at once, or an operation is two payments. It is not said what happens, and whether work stays paid, if work is covered but construction is not. ("every action ... has an exact price, fixed in advance" has the same difficulty.)
4. README says the record shows bounds when an operation is refused "because work is short". Theorem 12 says "A refused division shows ..." without that condition. A division refused for construction would (I infer) know its exact construction.
5. Theorem 17 speaks of "the same bounds of item 10". The bounds are introduced in item 9 (and, for division, 12); item 10 only says that they occur, and its names (`andLo_attained` ...) do not cover the division bounds, which are in item 12.

### Arithmetic checks (no fault found)

- 17 ÷ 5 = ⟨3, 2⟩: 2 + 2 + 3 = 7.
- 13 and 6 = 4: a = 4, b = 3, R = 3, p = width(18) = 5, T = 20, steps 4; work 4+3+3+20+4 = 34; price (34, 3).
- n = 22 (a = 5): work 20 + 4 + 4·(width 14 + width 16 = 4 + 5) + 15 = 75; construction 4 + 4 = 8; result ⟨11, 0⟩ costs 4 + 1 + 3 = 8. The 75 cannot be rebuilt from the four-part rule, because the prices of the other events and T of `shr` are not in these two texts.
- Theorem 12, all operands: (a,b) = (2,2) gives {5,6}; (3,2) gives {5,6}, 7 missing; (3,3) gives {5,6,7}; (4,2) gives {6,7,8}. (4,3): both ends occur (8÷7 gives 5, 14÷5 gives 8). (5,2): both ends occur (16÷3 gives 7, 26÷3 gives 9). All as stated.
- Theorem 13: down visits R − c + 1 places, up visits c, total R + 1, also when the result is 0 (c = 1). For 13 and 6: 1 + 3 = 4.
- Theorem 14: a + 1 + 3 = a + 4 = 3 + width(0) + width(x). Also right for x = 0.
- Theorem 15: b ≥ width(W) + 2 gives R ≥ 2^b − 1 > W. Right.

## C. From memory

**A run.** A program's entry function is applied to an input and evaluated in a fixed order. The counted steps are events, each priced as (work, construction). The run starts with an allowance, a pair too; an event happens only if both parts are covered. The run ends by returning a value, by failing (no case fits), by being refused, or by an interruption announced beforehand. A record lists the events, prices and end, and numbers the values made.

**17 ÷ 5.** Construction 7: quotient 3 has 2 binary digits, remainder 2 has 2, and the pair costs 3 (1 plus 1 per field). Construction pays for the size of what is made.

**13 and 6.** Work 34: the operand widths 4 + 3, room for the result 3, working space 20 (4 counters of 5 digits), and 4 steps (R + 1: find where the result ends going down, then write it going up). Construction 3, since the result is 4 = 100. I don't know why there are 4 counters.

**Refused.** What is left of the allowance does not cover the price of the next event in one of the two parts; the event does not happen, nothing is taken, and the run is over. I am unsure how this works for an operation whose work is paid before its construction is known.

**Theorem 12.** For a ≥ b ≥ 2, the construction of dividing an a-digit number by a b-digit number takes exactly the values from max(5, a − b + 4) to a + 4, except that 7 does not occur for a = 3, b = 2. A refused division shows the two ends.

**Not proved.** That the Lean definitions say what the official page of edition 4 says (only tested, on 983 cases); the input reading and printing of the program `e4run`; that the step counts of long division, product and shifts are enough; anything about real machines, time or memory. I am unsure whether the step count 1 for division by zero is proved (only two counts are said to be).
