# Three sentences about edition 4 that hold against an honest rival

PROPOSED; the owner decides. The page with them is `PAGE.md`. "Our best" always means the best program for edition 3 that I could write in one day; somebody may write a better one. Only the first sentence is proved against every program.

1. **To multiply two numbers of the same length costs less on edition 4 than with any program for edition 3 that gives the product as one number** (from 4 binary digits on, the numbers longer than those written in the program).
2. **A power modulo a long number leaves a record many times shorter than our best program for edition 3, for about the same work.**
3. **To find out whether a sorting network of 5 or more wires sorts every input, edition 4 needs no certificate, and if the answer is yes, its record is several times shorter than our best on edition 3.** It pays more work for that.

## How a skeptic checks each in five minutes

| Sentence | Do | Look for | Time of the runs |
|---|---|---|---|
| 1 | The two commands for products on the page. Then add 4j + 4·(binary digits of 2(j + 2)) for j = 65 to 127 | 4,819 work against 89,442, and 26,216 as the least for any program | below 1 s |
| 2 | The two commands for powers | the same result; 73,423 against 74,931 work; 739 against 50,007 lines | 12 s |
| 3 | The commands for 8 wires; then take out a comparator and check the returned input by hand | 176,876 against 52,638 work; 11,090 against 34,592 lines | 5 s |

## Why sentence 1 needs no best program

In edition 3 only `add` gives a number longer than all numbers that are there, by one digit at most: a difference isn't longer than its first operand, `length` and the entries of a tuple are bounded by the program and the input, and `get` and rules only hand on what exists. So a program that makes a number of L digits from numbers of at most k digits commits an addition with a result of every length k + 1, …, L. Its longer operand has at least j − 1 digits for a result of j, so it pays at least (j − 1) + 1 + 3j + 4·bits(2(j + 2)). With L = 2k − 1, the shortest product, the sum lies above the whole price of the one-line program for edition 4 at every k from 4 to 1499 (computed, `results/floor.txt`); beyond, the sum is above 6k² − 6k and the price of edition 4 is k² + 12k and a logarithm (INFERENCE by hand). At 64 digits: at least 26,216 against 4,819; our best 89,442.

The two conditions are needed. A program with a table of products inside beats any price for short numbers. And doubling a number costs 370 by `add` against 533 by `mul`, which a second reader noticed; hence "of the same length".

## What had to go from the page of `good-for`

- **"So products and divisions of long numbers cost less."** Only for a product wanted as a number. Montgomery's method on chains of base-4 digits, 4,434 rules made by a script (`rivals/mont.py`), needs 7 work for each pair of places. A power modulo a number of k digits, result, work and lines:

| k | Edition 4 | Edition 3, 144 rules | Edition 3, 4,434 rules |
|---|---|---|---|
| 8 | 5,033; 239 | 16,607; 11,406 | 8,519; 4,041 |
| 16 | 22,288; 481 | 69,904; 53,011 | 28,390; 16,288 |
| 24 | 73,423; 739 | 222,083; 178,710 | 74,931; 50,007 |
| 34 | 189,741; 1,051 | 568,547; 466,030 | **179,037**; 126,455 |

- **"Edition 4 pays about a ninth of the work" for the prime of 10 digits.** True against program 08, but powers are most of that work, and 34 digits is its size. With this rival about equal work is to be expected (INFERENCE: I didn't write the whole prime check for edition 3). What stays is the record. The reader before me expected that a better program could save a third.
- A larger base would push edition 3 lower still: the work for each pair of places stays 7 while the number of places falls (INFERENCE). It costs more rules, and matching is free. **The price list of edition 3 lets a program buy work with rules.** That is a fact about the prices that the owner may want to know, for edition 4 has it too.

## Two readers

Fresh subagents without any knowledge of Loom. The first read only program 18 and explained yes, no and the third answer rightly, wrote a network with 5 wires, predicted both answers and checked the input 1, 1, 1, 1, 0 by hand. Its complaints led to a mended page. The second tried to break the three sentences in their first form and did: sentence 1 lacked "of the same length", 2 and 3 were too general. Both pages were mended after that; **nobody new has read the last state.**
