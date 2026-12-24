# Reader's notes

## A. Sentences I had to read twice or could not understand

README.md

1. "Edition 4 is edition 3 with seven more operations on natural numbers: product, division with remainder, two shifts, and `and`, `or`, `xor` on binary digits." : "and `and`, `or`, `xor`" needs a second pass; "edition" is a new word to me at this point.
2. "What edition 4 means is said by its page, `compiler/m2/editions/E4/EDITION.md`, and by the reference evaluator, `reference/ocaml`." : "its page" turns out to be a special term (the specification document); "reference evaluator" is not explained; two authorities and no word on which wins.
3. "This page needs no knowledge of Loom." : "page" here means this README, two lines after "page" meant the specification.
4. "It is interrupted from outside, at a moment named before the run began." : "interrupted from outside" but fixed in advance; I could not tell what kind of thing names the moment or how a moment is named.
5. "*Work* stands for what is done, *construction* for the size of what is made." : "size" is not defined for anything but numbers until THEOREMS 21.
6. "**Construction is the width of what is made.**" : width was defined only for numbers, and the next lines charge 3 for a pair, which is not a width.
7. "**Work must be known before any digit is read,** since it is paid first." : the next sentence says a division has to know whether its divisor is 0, which looks like reading digits.
8. "working space, a few small counters." : no formula, so no work figure can be computed from the text.
9. "A counter has as many digits as numbers up to about 2(a+b) need, or, for a left shift, up to about 2R." : hard to parse ("as numbers up to ... need"); "about" in a price said to be exact.
10. "A long division has a buffer of b + 1 digits besides;" : "buffer" and "long division" (as against the other rows) unexplained.
11. "| `and` | common digits 1 | the smaller width | R + 1 |" : "common digits 1" means, I guess, "the digits that are 1 in both".
12. "| `shr`, shift to the right | ⌊x/2^y⌋ | at most a | b + R, or 1 if y is so long that the result must be 0 |" : R was defined as one definite number, but here it is "at most a", and the step count then uses R.
13. "| `divmod`, a ≥ b | ⟨⌊x/y⌋, x mod y⟩ | a + 4 | about 6(a − b + 1)(b + 1); the exact number is in OPERATIONS.md |" : y = 0 has width 1, so it also satisfies a ≥ b; which row wins is not said.
14. "The leading digits of the result may be 0, so its width has to be found first." : leading digits of a number are never 0 by the definition of width; it means the top places of the room R.
15. "Go down from the highest possible place until the first digit 1; then go up from place 0 and write the digits." : "place" not defined (counting from 0 is only implied); the case of result 0 is missing.
16. "**If an operand isn't a number,** the operation gives a fixed value \"none\" and costs a little work." : "none" is not among the three kinds of value; "a little" is not a price; construction not said.
17. "For all programs, all inputs and all allowances, unless it says otherwise." : no verb; "it" has no clear referent.
18. "**A program has one price on each input.**" : a program that runs for ever (previous bullet) has none.
19. "**The bounds that a refusal shows are true.**" : "refusal shows bounds" means nothing until the next sentence; refusal for construction is not mentioned.
20. "**Two step counts** are proved, those above. For the others the text only has the number." : "has the number" = states it without proof? Also "text" now means the Lean files.
21. "What isn't proved is said in [OPERATIONS.md](OPERATIONS.md): above all, that these definitions say what the page says. That is compared, on 983 documents." : compared with what, and what is a "document"?

THEOREMS.md

22. "All statements hold for all programs, inputs and allowances, and with every interruption from outside, unless something else is said." : with an interruption, several statements (4 in particular) do not read as true.
23. "It changes nothing in a run that finished." : "It" refers back to the bold heading.
24. "For the four operations whose result can be shorter than its operands allow, the width lies between two bounds that depend on a and b alone" : which four is only seen from the names, and the description fits others too (see B).
25. "`divmod_attained` says of the two bounds that a refusal shows that both occur, with the same exception." : garden path; three readings of "that ... that".
26. "The number of steps is also the construction that is paid, and the work is a + b + R + T + the number of steps." : T is never defined.
27. "**A left shift that can't be paid is known without its price** (`shl_certified`, `Width`)." : unclear; presumably "can be recognised without computing its price".
28. "The page says for each operation which digits of the operands it reads, as ranges of places (`digits`, `Digits`)." : understandable only after a second look; "(`digits`, `Digits`)" adds noise.
29. "No place above the width of an operand is named." : places start at 0, so is place number = width "above"?
30. "Take two pairs of operands with the same widths, and with zeros in the same positions of the pair." : I read it several times; I guess it means "x is 0 in one pair iff x is 0 in the other, same for y".
31. "If they agree in all digits of the ranges, then price, bounds and value are the same." : "the ranges" depend on which of the two pairs; "bounds" not restated.
32. "**The counter** (`counter_counts`, `Names/Count`). At the end it is 1 plus the number of values formed." : "the counter" was never introduced (and README item 3 used "counters" for something else).
33. "A number costs its width, a tuple 1 and 1 for each place, a marked value 2." : "place" now means tuple slot, elsewhere binary digit position.
34. "If the same name stands at two places, at whatever moments of a run, the same value stands there." : "places" now means locations in a machine state that was never described.
35. "This supposes that the names which the start document gives are in order: one name for one value." : "start document" unexplained; "in order" suggests sorting.
36. "Word for word as in edition 3: `held_cost_paid` (the values held at any moment cost together no more than the construction paid), `core_decides` and `dead_stays_dead` (a value that is no longer held is never needed again), `two_ways_one_run` (an earlier rule for names gives the same run up to names)." : "held" undefined, "core_decides" gets no gloss of its own, "an earlier rule for names" is unknown to me.
37. "**The same entry** (`Edition3.same_entry`, `Edition3/Entry`). It is let in here with an input if and only if it was let in there." : "let in" unexplained; "entry" meant a function in README.
38. "**The same names** (`Edition3.same_record`, `Edition3/Record`). The run with names is the same too." : what is a run without names?
39. "**Which programs these are** (`Edition3.up_onto`). All programs of this text that use none of the seven operations." : a fragment; I guess "the translations of edition-3 programs are exactly these".
40. "Of the 506 statements of edition 3, conditions of its structures counted, 484 stand here with the same words and 22 with others; `checks/beside.txt` names the 22." : "conditions of its structures counted" is opaque.

## B. Statements that look wrong or contradict each other

1. THEOREMS 12, "For b = 1 only a + 4 occurs." A divisor of width 1 is 0 or 1. y = 1: q = x (width a), r = 0 (width 1), 3 + a + 1 = a + 4. y = 0: theorem 11 says the construction is 3. So 3 also occurs. The sentence needs y > 0. (The general claim for b ≥ 2 I checked on a=b=2 {5,6}, a=3,b=2 {5,6}, a=4,b=2 {6,7,8}: it holds.)
2. README, "**Names.** The k-th value made has the name k; a division makes three, in the order quotient, remainder, pair." Contradicts THEOREMS section 5: "A division by zero forms only the pair".
3. THEOREMS 19, "If m values were formed before it, the quotient has the name m + 1, the remainder m + 2 and the pair m + 3." Stated without y > 0; same contradiction.
4. README, "A division gives the pair ⟨quotient, remainder⟩. It costs the widths of both numbers, and 3 more for the pair" : false for y = 0 (cost 3, table row and theorem 11).
5. THEOREMS 9, "the four operations whose result can be shorter than its operands allow" (and, xor, mul, shr). A left shift's result (width a + y) is also usually shorter than the a + 2^b − 1 the widths allow, and so is a division's (theorem 12). Either the description or the count is off.
6. README, "Work ... depends on the widths, and not on the digits, except that a division has to know whether its divisor is 0" against the heading "Work must be known before any digit is read": to know that y = 0 one must read y (width 1, one digit).
7. README, "**A program has one price on each input.**" A program that calls itself for ever never returns and has no price; the bullet just before says such programs exist. THEOREMS 4, "Let p be the price of a program on an input", has the same gap.
8. README, "It returns exactly if the allowance covers this price in both parts." A program with a price may end in failure (no case fits), which is not returning (THEOREMS 2 and 4 say "finishes"). It can also be interrupted although the allowance covers the price; THEOREMS says its statements hold "with every interruption", which makes theorem 4 look false as worded.
9. README table, "Room R ... at most a" for shr: with widths a, b the largest result width is a if b = 1 (y may be 0), otherwise max(1, a − 2^(b−1)). R as defined is that number, not "at most a"; the step count b + R depends on which.
10. (Possible, not certain.) THEOREMS 18 gives formed values the names 1, 2, 3, …, while 23 speaks of "names which the start document gives". If the start document already uses names, value number 1 formed by the run would seem to collide with a given name 1, and "one name for one value" among the given names does not exclude that. Something is left unsaid.

Arithmetic checked and found right: n = 22 gives ⟨11, 0⟩; theorem 29 with a = 5 gives work 20 + 4 + 4·(4+5) + 15 = 75 and construction 4 + 4 = 8 (= 4 for 11, 1 for 0, 3 for the pair); 17 = 3·5 + 2, cost 2+2+3 = 7; 6·7 = 42 has 6 digits; width of 5 is 3; R − c + 1 + c = R + 1; a + 1 + 3 = a + 4; 484 + 22 = 506; 132 + 305 + 546 = 983. No work figure of a single operation can be checked from these two texts, since the counter sizes are only "about".

## C. In my own words, without looking back

- **A run:** evaluating the program's entry function on an input, in a fixed order, as a sequence of priced events. Each event is paid from an allowance (work, construction) before it happens; if either part is short it is refused and the run stops. It ends by returning, failing (no case fits), refusal or a pre-announced interruption. A record lists events, prices, the end, and numbers each new value.
- **17 by 5:** construction 7. Quotient 3 (2 binary digits), remainder 2 (2 digits), and 3 for the pair (1 for the tuple, 1 per slot). Construction pays for the size of what is made. The work is something else, depending on the widths 5 and 3; I could not compute it.
- **Why `and` has R + 1 steps:** R is the most digits the result could have given the operand widths. One first walks down from the top to find the highest 1 (R − c + 1 places, c the true width), then walks up writing c digits. Total R + 1.
- **Refused:** the next event costs more than is left in work or in construction; nothing is deducted, the event does not happen, and the run is over.
- **Theorem 12:** for dividend of width a ≥ divisor width b ≥ 2, the constructions that actually occur for a division are all integers from max(5, a − b + 4) to a + 4, except that 7 does not occur for a = 3, b = 2. For b = 1 it claims only a + 4 (which I think forgets y = 0).
- **Not proved:** that the Lean definitions agree with the specification page (only compared on 983 test documents); the document reader and printer; the step counts of long division, multiplication and shifts; anything about real machines, their time or memory, including running out of room.

Unsure: what a "start document" is, what "held" means exactly, and how work is assembled for any one operation.

## D. Programmers' part: sentences a careful outsider would misread

1. "`lake build` also builds `../E3`, into its own `.lake`; its files are only read." : reads as "nothing is written there" although a `.lake` is written, apparently there; "its own" and "its files" are ambiguous.
2. "**If edition 3 grows** by a file, a theorem or a program, nothing here has to change." : adding a theorem to a file that is read here changes that file, and two sentences later a changed read file makes check 6 fail.
3. "**An edition that is frozen never changes again,** its proofs included, since later ones are built from it. It may get new files." : "never changes" and "may get new files" look contradictory.
4. "It stands on its own feet from then on, but nothing compares its text of edition 3 with `E3` any more." : "It" could be the new edition or `Edition3/Real.lean`.
5. "python3 -B checks/quotes.py         1  the quotations written here stand in their pages" : reads like a garbled assertion; it means "checks that quotations here occur in the specification pages".
6. "python3 -B checks/build.py          3  no warning; no sorry, no axiom beyond Lean's three; the kernel again" : "the kernel again" means nothing to an outsider.
