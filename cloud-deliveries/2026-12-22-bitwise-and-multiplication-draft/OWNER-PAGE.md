# Multiplication, division and bitwise operations: one page for the owner

**PROPOSED.** Compiled Loom programs can add, subtract and compare numbers of any length. This draft adds multiplication, division with remainder, shifts, and AND, OR and XOR. The rules come from the pages that already exist. The functions are written and tested, but they are not yet part of the compiler.

## What one gains

A set of vertices can be one number: bit v is 1 if vertex v is in the set. Then intersection is AND, union is OR, symmetric difference is XOR. A colour class S contains no edge at v exactly when S AND N(v) = 0. The prices for subsets of 100 vertices, in units of work:

| Step | Price |
|---|---:|
| S ∩ T, S ∪ T or S △ T | 538 |
| put a vertex into S | about 845 |
| is v in S? | about 244 |
| S ∩ T with today's operations, S and T as tuples of 100 zeros and ones (estimate) | about 7,000 |

The advantage grows, since the machine handles 32 vertices in one step. Multiplication and division open exact arithmetic: residues, greatest common divisors, primality certificates, determinants.

## What it costs

- **Price.** For a number of n digits, a bitwise operation costs about 5n, the number 2^n about 2n to 4n, a product of two such numbers about 2n², a division of 2n digits by n about 16n².
- **Is the price fair?** The price always covers the arithmetic. A sum pays about 1 unit for each nanosecond. The new operations pay from about 1 to 7 units, for one-word numbers, to over 1,000, for long products. One price is far too high: dividing two numbers of the same length (question 3).
- **What the price does not cover:** writing long results into the record in decimal. For a result of 135,000 binary digits that takes half a second, for an event of 524,000 units. Sums have this problem today, but shifts make it easy to meet. It can be repaired without changing any record.
- **Building.** Ten small steps, each tested alone. The three bitwise operations can be ready after step 4.

## What must be decided

1. **How does a record show the digits that were read?** Today it lists them one by one. A product of two numbers of more than 167 binary digits would then exceed the largest allowed record. *Recommended:* write ranges, such as "digits 0 to 99 of the first number". This is needed before anything is built.
2. **One zero or two?** The pages for E3 and for division contradict each other. If a program computes the divisor 5−5, the division page would not recognise it as zero. *Recommended:* the number zero has one fixed name in every program.
3. **Should division become cheaper when the two numbers have nearly the same length?** The page charges for 100 rounds where one round is enough. For two numbers of 100 digits the price would fall from 81,485 to 1,693. *Recommended:* yes, before the edition is frozen. The draft still has the present price, because that one has been reviewed.
4. **All seven operations in one edition, or the bitwise ones first?** *Recommended:* one edition, built with the bitwise ones first. If the graph colourings are urgent, two profiles are better, because then they don't wait for questions about division.

Ten smaller questions are in OPEN-POINTS.md, each with a proposal and at least two other answers.

## How far to trust this

The expected answers for 245 test programs were fixed before the functions were written. A second reader, who saw only the pages, got the same answers. The functions agree with Python on about 900,000 inputs in each of five builds, and 37 deliberately planted errors were all noticed. **Not done:** no compiled Loom program has used the functions, and nobody outside this draft has reviewed it.
