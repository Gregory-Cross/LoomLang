# For the owner: what should and, or, xor and the two shifts cost?

After the edition is adopted these prices stay. All lists below are safe: none is too low for any pair of numbers. I searched all small numbers and proved the rest.

**How Loom prices so far.** Every operation on two numbers pays for four things: the length of both numbers, room for the result, some working space, and the steps. Only the lengths decide, never the digits.

| Length of the two numbers | Draft | Author, exact | Author, simple | My proposal |
|---|---:|---:|---:|---:|
| and: 1024 digits with 1 digit | 3124 | 13 | 19 | 1076 |
| or: 1024 with 1024 | 5174 | 4141 | 5170 | 4149 |
| shift right: 1024 by an amount of 1024 digits | 2098 | 2 | 50 | 2098 |
| six real programs together, against the draft | 0 % | −17 % | −8 % | −9 % |

**The draft.** Easy to remember, same four things. But it is not true: it charges and, or, xor for about twice the steps they need, and more with a short mask. Writers would avoid masks for no good reason. *Later:* they pay that for good.

**The author's exact list.** It counts the steps rightly, and I found the same count before I read it. But it stops paying for the length of both numbers, and does so only for "and" and "shift right". So there are two principles, and odd things follow. Shifting 1 by 2 costs 2, while the same shift refused because of a wrong operand costs 4. And a shift becomes a cheap test for zero: 27 instead of 1077 for a long number. Everybody would write that trick. *Later:* the exception must be explained for ever, or all older prices must change too.

**The author's simple list.** It has the same exception, and still charges twice the steps. *Later:* the same trouble for less gain.

**My lean: the draft with one change.** Pay the steps of and, or, xor as they are: **the places of the result, plus one.** One rule for everything, easy to remember, and true in the steps. *Later:* a short mask on a long number stays dearer than it must be, 1076 instead of 13. Comparing the same two numbers costs 1078 today, for the same reason. If you ever want that cheaper, change it for all operations at once, in a new edition.

**Decide at the same time, since it closes too:**
1. Dividing a shorter number by a longer one pays its steps twice. I would halve them: 4209 instead of 5237 at about 1024 digits. The other prices of product and division fit the rule.
2. Zero shifted left by a long amount asks for an enormous price, though the answer is zero. A row of its own would cure it. This can wait for a later edition, as a new row.

Your choice: the draft, the exact list, the simple list, or the draft with the one change; and yes or no to point 1.
