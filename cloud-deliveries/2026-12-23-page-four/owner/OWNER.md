# Edition 4: what waits for the owner

PROPOSED. The page is written as if each answer were yes. "Yes to all" is possible: then `OWNER.patch` takes the word PROPOSED and the marks (Q1) to (Q3) off the page, and nothing else changes. After the freeze another answer is a new edition.

## The three answers

| | Question | Lean | If no |
|---|---|---|---|
| Q1 | **`and`, `or`, `xor`: is the number of steps R+1?** R is the greatest width that the result can have | Yes. It is what the steps really come to. The older count, 2(m+1) with m the greater width, is about twice as much | The other price. 105 of the 508 documents of the test set change |
| Q2 | **A division makes three values. Do they get their numbers in the order quotient, remainder, tuple?** | Yes. The parts then have lower numbers than the whole, as everywhere else | Other names in every record with a division by a positive number, and for all values formed after it. No price and no result changes |
| Q3 | **If a division finds no room for its buffer, does the run simply end as incomplete, without a line for the division?** | Yes, for this edition. It says nothing false, and a sum without room ends so already | A new kind of line, "stopped while the result was being measured" |

**Where each stands, and what a no costs exactly**

| | Places on the page | Elsewhere |
|---|---|---|
| Q1 | The second paragraph. Table E4-b, prices: the cell γ of `and.natural` and that of `or.natural`, `xor.natural`. The paragraph "Why the price is so". The row BITWISE of table E4-h. [`Q1-no.patch`](Q1-no.patch) makes all these changes and passes the checks against an evaluator with the other price | The descriptor: `gamma` of three rows (in the patch). The evaluator: one line, `bitwise_steps`, then new pins. The compiled side: one line, `A4_BIT_STEPS`. The test set: 95 documents get another grant and record, 10 another record only. SOURCE: `claude/cloud-2026-12-23-set-for-seven`. I ran the evaluator with that price on the unchanged set: the same 105 documents differ |
| Q2 | The second paragraph. E4-c, "A division by a positive number forms three": the one sentence with the order. The example, E4-i: three names | The descriptor: `names.division`. MEMBERS stays: `natural_stages` goes by `role`, `slots` by place. The evaluator and the compiled side: the place where the three names are given. The comparer, which asks for this order. The test set: 43 records and no document. SOURCE: the same branch. NOT RUN here |
| Q3 | The second paragraph. E4-e, "No room for the buffer": the last sentence | MEMBERS: a new value of `after` in `stop` and in `HostStop`, and a Release of [w,0] behind it. The evaluator, the compiled side and every comparer get one more ending. No record of the test set changes, since no start can bring it about. The five ways are in DIVISION.md of `claude/cloud-2026-12-23-seven-in-compiled-programs` |

## Two more questions, which can't be put after the freeze

They aren't built into the page. It holds today's rule in both.

**1. Shall a refused division show only the constructions that can really occur?** Today the record of a division refused for work says "from 5 to R". The lower end could be max(5, a−b+4). Lean: **yes, and before the freeze.**
- It is more than a sharper bound. With it the range is exact: each number in it occurs. Only for the widths 3 and 2 does one number too many remain. Every other operation shows exactly what can occur, so this would end the one exception on the page. Proof: [SHARPER-S.md](SHARPER-S.md).
- Cost now: one line of the evaluator ([`sharper-S-evaluator.patch`](sharper-S-evaluator.patch), then new pins), one line in `a4_nat.c`, one in the test set's writer, the Lean text, and two cells here ([`sharper-S.patch`](sharper-S.patch)). 2 of the 508 documents get another record, `divmod-ordinary-Z` and `second-divmod-C60`. No price, result or grant changes. Page and evaluator with both patches agree in all checks.
- Cost later: a new edition.

**2. Shall the division of a shorter number by a longer one pay its steps once instead of twice?** SOURCE: `claude/cloud-2026-12-23-review-of-prices`, OWNER.md, point 1, with the lean yes. I found no answer to it on any branch that I read. Today γ is 2R where the steps come to R at most: 1 ÷ 2 needs 5 and pays 10.
- Cost now: the cell γ of `divmod.short`, one line each in the evaluator and the compiled side, new grants for the documents with such a division. NOT RUN.
- My lean: yes, for the reason of Q1, that a price should be the count of its steps. If this comes at the wrong time, no is safe: the price is too high, never too low.
