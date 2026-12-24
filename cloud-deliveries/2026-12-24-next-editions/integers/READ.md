# The integer draft: its choices, and thirty more questions

Subject: PAGE-1 and PAGE-2 of dot/0632 at `2f310e8d` ("the draft"). Its own list is OPEN-CHOICES.md; the order, the comparison and the judgments here are mine. SOURCE for our files and for what I ran. What other languages do: Rocq's a/0 = 0 and a mod 0 = a (8.18) and SMT-LIB's choice of the never negative remainder with division by zero left unspecified come from a web search; −7//2 = −4, 7//−2 = −4, 7%−2 = −1 and −7>>8 = −1 from running Python; **all else on languages is from memory and not looked up**, since their pages couldn't be reached from here.

**Verdict.** The arithmetic is right and the pages can be followed. They aren't ready to be decided on: the price of a division is out of line by a factor of 48, one of the owner's own candidates for x/0 is missing, and the first question, whether 5 becomes two values, is answered in passing.

## A. What has to be mended first

1. **Division costs 48 times that of naturals.** Two numbers of 100 digits: 885 today, 42,498 in the draft; of 1,000 digits, 8,109 against 4,024,122. The draft counts a round for each digit of the dividend, where edition 4 counts one for each digit of the quotient, by the owner's decision of 2026-12-23. The signs need only one more correction at the end. The `and` costs 3.4 times the old one, `add` 1.5 times, `mul` the same.
2. **The primitive sum isn't cheaper than today's program.** Program 12 of the shelf adds numbers with signs by two definitions. Run in the evaluator, with the call and its reads ([today.txt](today.txt)): 3 + 4 costs 43 there and 68 in the draft, 3 − 4 costs 69 and 68, two of 100 digits 647 and 788. A clear gain comes only with two negative ones (1078 and 788) or when they cancel (−255 + 255: 163 and 120). So with these prices integers buy short programs, not cheap ones. The page doesn't say it.
3. **DESIGN's own proposal for x/0, "an answer of its own, undefined", isn't among the two that were worked out.**
4. **"Bare none" is the wrong word** for choice A: in edition 4 a bare none is one without a payment, and here 5 is paid. It means the admitted none.
5. **Old operations on the new values** (`add`, `get`, `length`, `compare`): the pages say nothing that settles it. The reader stopped at both questions on them.
6. On a refusal for work the draft writes the interval 2..R. Edition 4 writes the widths that can really occur. For −1 shifted by 255 it says 2..257 where 130..257 is known from the lengths.

## B. The choices

| Choice of the draft | The case that separates it | Mathematicians; other languages | My view |
|---|---|---|---|
| **5 the natural and 5 the integer are two values**; no operation takes one of each | `iadd(2, natural 3)`: none, not 5 | one number, ℕ ⊂ ℤ. Lean and Rocq: two, joined by a written or inserted map. Haskell: two, by hand. Python: one | **one value.** See C |
| **−n is kept as sign and n**; "−0" is refused | −8: 4 digits, against 3 if the second row counts −1, −2, −3 as 0, 1, 2 | sign and size is how one writes; most libraries for long numbers do so. Lean's own definition and program 12 of our shelf count from −1, and then −0 can't even be written | either. The decision "two rows" fits both. Sign and size prints as it is kept |
| **the sign costs a cell** | 5 as an integer costs 4, as a natural 3 | – | no: put it in the header, like the kind. Then nothing gets dearer for numbers that aren't negative |
| **never a negative remainder**, for all signs (decided) | 7 by −2: (−3, 1). Python gives (−4, −1), C (−3, 1); for −7 by 2 Python (−4, 1), C (−3, −1) | number theory and SMT-LIB: as here | right, and rightly without a rival |
| **the remainder is an integer**, not a natural | `get(t, r)` gives none until r is converted | r is a natural number | falls away if there is one kind |
| **x/0: none (its lean), or (0, x)** | −7 by 0 | see D | (0, x) |
| **digit by digit as if endless ones stood before a negative number** | −1 xor 255 = −256; by sizes 254 | the usual reading; Python, Haskell | right, but nobody asked for it yet. It can wait |
| **shift right rounds down** | −7 by 8 places: −1, not 0. DESIGN has "a shift by more than the length gives 0" as decided, for naturals | Python; C on most machines | right; the old sentence needs "for naturals" |
| **new names** (`iadd`, `isub`) beside the old | sub(2,5) = 0, isub(2,5) = −3 | – | needed: old records are frozen. Under one kind only `isub` and `idiv` are new for numbers that aren't negative |
| **a wrong kind counts its length**, a tuple of j as j | `iadd((), −1)`: 3, edition 4 would say 4 | – | keep edition 4's 1. Nothing gained by a second rule |
| **a new number for each result**, also 0 | – | – | right, decided |

## C. Two values that look alike: what a person meets

- *The mean of a list.* Sum with signs, divided by its length. The length is a natural, so `idiv(sum, length)` is none. No message, just none, and it runs on through every later step.
- *A place in a list* that was computed with integers finds nothing until it is converted.
- *The result.* `I(5)` and `5` print differently or, worse, alike. A comparison of the two gives neither less, equal nor greater.
- In favour of two: a number that must not be negative can't become so by oversight. With one kind `isub(2, 5)` slips into a sum as −3 and is noticed only by an operation that doesn't take it.

DESIGN's words, "written in one of two rows of numbers, one for 0, 1, 2, …", fit one kind well: the first row *is* the naturals (INFERENCE). The draft names this rival in half a sentence and prices nothing for it. **Smallest case against me:** the old `compare(x, 0)` gives none exactly if x isn't a natural, and programs use that as a test. It goes on working if the old operations keep refusing negative numbers.

Which way back is easier? From two to one: a later edition accepts mixed operands, and what was none gets an answer. From one to two: programs that work stop working. That speaks for two, if the owner is in doubt.

## D. x divided by 0

| Program | none | (0, x) |
|---|---|---|
| check x = y·q + r | breaks off with none | right for every x |
| and r ≥ 0 | none | wrong for x < 0 |
| does g divide a? (r = 0) | none for g = 0, neither yes nor no | right: 0 divides only 0 |
| do a and b leave the same remainder by m? | none for m = 0 | right: only if a = b |
| the mean of an empty list | none: one sees that something is wrong | **0, silently wrong** |
| place x mod n in an empty table | none | none, as nothing stands there |
| Euclid's algorithm, the gcd check of 0629 | never divides by 0 | the same |

So quotients suffer from (0, x), and divisibility suffers from none. *Undefined* as an answer of its own suffers like none, but can be told from "you gave me a list". Rocq computes (0, x), and as far as I remember Lean and Isabelle too, so that theorems hold without a condition; Python and Haskell raise an error. The natural 7 divided by 0 gives (0, 7) since edition 4.

## E. Thirty more questions

[questions.tsv](questions.tsv), my answers [mine.tsv](mine.tsv) (pushed before the reader began), the reader's [reader.tsv](reader.tsv), the comparison [compare.txt](compare.txt). The reader saw the two pages and the questions, nothing else (by instruction, I can't prove it).

- **28 of 30 agree** in result, work and construction, and dot's model agrees on the same 28. The two others are `add(2, 3)` and `get((5), 0)` with an integer: **the pages are silent**. The reader found three readings for the first.
- Of dot's 13 planted faults these 30 notice 10. They miss a remainder with the divisor's sign, since my negative divisors all go evenly; mixed operands; and "−0". The 120 of the delivery notice all 13, by its own log.
- The reader's other remarks that count: no formula for the lack of work is given; that nothing is paid when only construction is short is said for sized rows alone; when the amount of a right shift may be read isn't said; "case 116" and the "answer sheet" are named, but aren't on the pages.
