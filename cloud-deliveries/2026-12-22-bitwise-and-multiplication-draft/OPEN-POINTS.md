# What the pages leave open

Each point has the proposal of this draft and other answers. All answers are PROPOSED. The facts are SOURCE with a page, or were measured here. Points 1, 2 and 6 matter most. Points 1 and 2 must be settled before any code, because records and names depend on them.

## 1. How does a record show the digits that a size pass has read?

SOURCE · E3 writes one entry for each digit, for `add`. The reference does the same for `divmod` in batch 8, three times for each committed division (size pass, Stage, Commit). SHIFT and BITWISE instead say "a bounded index range with direction, or a checked reference to equivalent origin evidence". MUL and DIVMOD say nothing about the form.

Measured (`measure/RESULTS-record.txt`) · A record may have 4,000,000 bytes (`a1_records.c`). With one entry for each digit, a product of two numbers of more than 167 digits would end the run. So would a division of 192 digits by 96. For `add` that happens at about 35,000 digits.

- **Proposed:** ranges for all seven, as in EDITION-DRAFT E4-e: first, last, position, sweep. They say which digits were used, not how often.
- (b) Ranges and the number of times that the page's schedule reads them. This is the page's full claim. But an image divides word by word, so it would compute the number and not observe it. For `divmod`, that number is the count of ones in the quotient.
- (c) One entry for each digit, as now. Exact, and useless beyond about 170 digits.
- (d) A digest of the list of entries. Short and exact, but the image would have to run the slow schedule to form it.

`add` and `sub` could take the same form in E4. Their list is the reason that their size pass goes digit by digit.

## 2. The number zero has two names

SOURCE · B8-RECORDS: at width one, the divisor is compared "with the canonical zero identity that the descriptor fixes, which exists even when no zero node was admitted or built". E3-c: without a zero in the catalogue "the first computed zero takes ["formed",k] like any miss".

INFERENCE · Both together are wrong. Take 7 divided by (5−5) in a program without the constant 0. The divisor is a zero with the name `["formed",1]`, so the identity test says "positive", and the row for positive divisors would divide by zero. A second reader, who had only the pages, found the same. The starts `computed-zero-divisor` and `computed-zero-divisor-seeded` test it.

- **Proposed:** in E4 every zero has the name `["canonical","natural-zero"]`, as an always present constant, like the empty tuple and none. Making it advances no counter. In batch 8 the reference does use up a number for a zero that it makes (G18: the tuple is `["formed",2]`). E4 would differ there.
- (b) Keep E3's names, and let the quote ask the divisor's block whether it is zero, a mark set when the block was made. Smaller change. But the quotient's slot still needs a canonical zero, so equal contents would have two names.
- (c) Keep E3's names, and seed the zero only in programs that write `divmod`. Then the names in a record depend on an operation that may never be reached.
- (d) Read the digit under the hold. Then the price would have to be the same for zero and one, against DIVMOD-ZERO.

## 3. One profile or two? Which edition?

SOURCE · E3 rejects `divmod` and knows no other of the seven. It has fixed digests.

- **Proposed:** a new edition E4 with one profile a4-pair on top of a3b-pair. The bitwise operations can be built first; until a row is built, the emitter refuses it.
- (b) Two profiles: a4a-pair with `shl`, `shr`, `and`, `or`, `xor`, and a4b-pair with `mul` and `divmod` as well. The set applications then don't wait for points 2, 6 and 8. More files to freeze. This is the better choice if the first applications are urgent.
- (c) Extend E3 before it is frozen. It would reopen everything that has already been compared.

## 4. The names of the operations

SOURCE · The reference and `compiler/src` have `divmod` and, in the older driver, `mul`. SHIFT uses the row names SHL and SHR.

- **Proposed:** `mul`, `divmod`, `shl`, `shr`, `and`, `or`, `xor`.
- (b) `multiply`, `divmod`, `shift-left`, `shift-right`, `bit-and`, `bit-or`, `bit-xor`: plainer, and no confusion with a later logical `and`.
- (c) DESIGN's `shift(x,n)`, with a second name for the other direction.

## 5. Does the screen of B14 cover the seven?

SOURCE · E3-d screens "each live Add, Sub, Compare and get". DESIGN §16.6: "In A-3 a primitive cannot take a case analysis directly".

- **Proposed:** yes, both operands of all seven.
- (b) No, and a structural none in an operand makes the event a wrong kind. This changes a rule that the owner decided for A-3.
- (c) Lift the screen for all operations in E4. A question of its own, and not one for this draft.

## 6. The price of a division grows with ab, its work with (a−b+1)b

SOURCE · DIVMOD: γ = 8a(b+1)+2R, for a schedule that "visits a rounds". The first b−1 rounds can't produce a digit of the quotient, since a prefix of b−1 digits is always below the divisor.

INFERENCE · Load these b−1 digits at once and make K = a−b+1 rounds. One pass then takes at most (b+1)+(b−1)+K(3b+4)+b+3 steps, and twice that is at most γ' = 8K(b+1)+2b+2R. For two numbers of 100 digits the price falls from 81,485 to 1,693. For 200 by 100 digits it falls from 162,693 to 82,901.

Measured · At equal lengths of 10,000 words, the present row pays about ten million units for each nanosecond of work. A sum pays one.

- **Proposed:** the owner takes γ' before E4 is frozen. Later, the change means a new edition. Until then this draft and its starts keep the page's price, since it is the reviewed one. Reduction modulo a number of about the same length, the usual case in exact arithmetic, then costs about as much as a few sums.
- (b) Keep the page's price for good. Nothing is reopened, and programs that reduce often pay far more than they use.
- (c) A flat smaller factor in place of 8. Keeps the shape and doesn't mend the case a ≈ b.

## 7. The form of a certified stop

SOURCE · SHIFT: record "the certified inequality, the row and the operands", with b and W, and tagged end points a+2^e+δ. No page gives member names.

- **Proposed:** `requested` and `deficits` are `[null,null]`, and `work_certificate` has row, width, available and the exponent. The end points of S and D are written as numbers.
- (b) Tagged end points, for example `{"base":1,"power":64,"plus":-1}`, as the page has them. Needed for the amount 2^200 and more, if a record must stay short. A width b costs b digits as a number.
- (c) Always form w, with longer numbers. Then the first question is point 9.

INFERENCE · The same operands can give a certificate at one grant and an exact price at the next: 1 shifted by 4 has a certificate at W = 1 and a price at W = 2. That is the page's rule and not an error.

## 8. The names that one division makes

SOURCE · E3-c has one counter that "advances only on committed misses". A division can make a quotient, a remainder and a tuple in one Commit. The pages don't give their order.

- **Proposed:** quotient, remainder, tuple, as the reference does it. If quotient and remainder are equal and new, both slots have the one new name, and the second stage says `alias_of_staged_child`, again as in the reference.
- (b) The tuple first, then its fields.
- (c) Three separate events. This changes the price rows, which speak of "one atomic primitive event".

INFERENCE · Two more things to decide with it. What the build does: its event step reserves room for one new number name, and a division needs two and a tuple's. And DIVMOD-ZERO's origins, which exist only for the zero divisor.

## 9. Prices and balances beyond 64 bits

SOURCE · SHIFT calls an overflow "a build fault". The page's own example B9-01 has w > 2^64 and pays it. The runtime's accounts are of type `size_t` and its counters end at 2^62.

- **Proposed:** a limit of the build, named in the run's last words, and the run counts as incomplete. No real machine makes 2^60 steps.
- (b) Accounts of 128 bits. This moves the limit and removes B9-01, but not 0 shifted by 2^200 at a grant of 2^300.
- (c) Accounts of any length. The page is then met in full, and every step of every program becomes slower.
- (d) E4 refuses grants of 2^60 and more before entry. Clean, but a change of the domain that the reference would have to make too.

## 10. Is the size pass allowed to be shorter than the page's?

SOURCE · DESIGN D1958: "The following abstract price includes the read-only size pass even when a build can obtain the same answer faster." MUL: the pass "scans binary product columns".

- **Proposed:** the image goes over all digits twice, word by word. So the ranges in the record are true. `mul` and `divmod` cost the machine twice the least.
- (b) Keep the product of the size pass as the staged result. MUL: "counts the logical width without constructing a result node". The work hold does cover R digits, but at a construction stop the result would already exist. This needs a decision and halves the time.
- (c) Decide the width of a product from its top words, and go through all only in doubt. Then the digits that were read depend on the numbers, and the record would have to say so.

## 11. The set S for a division is wider than needed

SOURCE · DIVMOD: 5..R, "a sound enclosure".

INFERENCE · For b ≥ 2 the quotient has max(1,a−b) or a−b+1 digits and the remainder 1..b. So 4+max(1,a−b)..R is also sound. Even R isn't always reached: at widths (3,2) it is 7, and only 5 and 6 occur.

- **Proposed:** the page's 5..R.
- (b) 4+max(1,a−b)..R. More construction stops would show already at the work stop.
- (c) The exact set. It needs a proof for each pair of widths.

## 12. The price of a left shift is a staircase

SOURCE · The owner chose the quote from headers alone (S-1). R = a+2^b−1 depends on the width of the amount, not on the amount.

INFERENCE · 1 shifted by 31 costs 104 units and by 32 costs 174. From 64 to 127 the price is always 308. The price of a shift by n is at most about 4n+3a and a few dozen units.

- **Proposed:** leave it. The choice is made, and the factor is at most about 2.
- (b) Read the amount in a first paid step and then quote exactly. Two events, or a new kind of row.
- (c) A constructor `bit(n)` for the one-element set. A new operation.

## 13. Interruptions

SOURCE · E3-e defines three places for a scheduled interruption. The present images answer "a scheduled stop in E3 is not supported yet" (`a1_runtime.c`).

- **Proposed:** the three places, unchanged, for the seven. The 21 `stop-` starts wait until the images can do it for E3.
- (b) Add a place after the work hold, before the size pass, where a long pass really is interrupted.
- (c) No interruptions in E4 at first.

## 14. The price does not cover the writing of long results

Measured (`measure/RESULTS-record.txt`) · A committed event writes its result in decimal twice. `m1_nat_decimal` needs time in proportion to the square of the length. For a result of 4,224 words this takes 0.54 s, for an event that costs 524,406 units. So a program with a grant of 10^9 units could run for a quarter of an hour. This is not new: a sum of such numbers has the same record. But today such numbers come only from long constants, and `shl` makes them from two small ones.

- **Proposed:** a faster conversion, nine decimal digits for each pass in place of one, and the text of Stage used again for Commit. Together that is about 18 times faster, and no byte changes. INFERENCE, NOT RUN.
- (b) A result above some length is written in binary or hexadecimal only. This changes the record.
- (c) Charge the record. The pages put it into "separate bounded accounts" on purpose.
