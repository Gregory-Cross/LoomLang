⟦3⟧# What edition 4 is good for

*Why seven more operations, and what do they change?*

In Loom every step has a price given by an exact rule: longer numbers cost more. Every run writes a **record**, a file with about one line for each step and what was paid. *Work* pays for effort, *construction* for new values. An *edition* is one set of operations and prices. Edition 3 can add, subtract and compare whole numbers, and its rules can take a labelled value apart for nothing. Edition 4 also has the product, the division with remainder, two shifts, and `and`, `or`, `xor` on binary digits. The old operations keep their prices, so every program for edition 3 runs on edition 4 for the same price.

Any new program looks good beside a slow old one. So each sentence here stands against the best program for edition 3 that we could write.

1. **To multiply two numbers of the same length costs less on edition 4 than with any program for edition 3 that gives the product as one number.** The numbers must have at least 4 binary digits and be longer than every number written in the program, the lengths of its tuples included.
2. **A power modulo a number of 24 binary digits leaves a record 67 times shorter than our best program for edition 3, for about the same work.**
3. **To show that a sorting network sorts every input, edition 4 writes a shorter record than our best program for edition 3: 3 times shorter at 8 wires, 11 times at 12.** It pays more work for that.

⟦/⟧⟦3&!2⟧To try it you need Linux and the evaluator, the program that runs Loom: ⟦/⟧⟦2&3⟧The files of parts 1 and 2 also run [in the browser](RUN.md#in-the-browser-on-any-system), which shows the same results and prices but writes no record. To type the commands here you need Linux and the evaluator, the program that runs Loom: ⟦/⟧⟦3⟧[page 1](RUN.md#the-reference-evaluator-on-linux) builds it in the folder `loom-linux` beside `LoomLang`. Type everything in `LoomLang`. Each check takes less than a minute.

## 1. A product

Two numbers of 64 binary digits, first on edition 4, then on edition 3:

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/edition-4/product-4.json
```

```text
Result: 130337337194775498390967529402409136847
Paid in all: 4819 work and 127 construction.
The record had 9 lines and 21477 bytes. It was not kept.
```

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/edition-4/product-3.json
```

```text
Result: 130337337194775498390967529402409136847
Paid in all: 89442 work and 12932 construction.
The record had 2214 lines and 7483218 bytes. It was not kept.
```

**Why no program for edition 3 comes near.** This product has 127 digits. Only an addition can make a number longer than those that are there, and by one digit at most. (`length` gives the number of fields of a tuple, and all tuples get their fields from the text of the program.) So a program that starts with 64 digits, and has no longer number and no tuple of such a length written in it, needs 63 additions, one for each length from 65 to 127. By the [prices of edition 3](SHEET.md#expressions-and-prices), which edition 4 keeps, they cost at least 26216 work together. The product costs what [the page of edition 4](../../compiler/m2/editions/E4/EDITION.md) says for `mul`, and the few steps around it. Add it up yourself: a result of j digits costs at least 4j + 4p, where p is the number of binary digits of 2(j + 2).

The same sum for other lengths comes out above the price of edition 4 from 4 digits on, and about 6 times above for very long numbers. To double a number, an addition is cheaper than a product: the sentence needs two factors of the same length.

It also needs a product that is wanted as one number. Edition 3 can keep numbers as chains of digits instead, and then it can be as cheap as edition 4. That leads to the second sentence.

## 2. A power

6423337 to the power 14089501, modulo 11951133, all numbers of about 24 binary digits. Most of the work of checking that a number is prime goes into such powers.

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/edition-4/power-4.json
```

```text
Result: 710113
Paid in all: 73423 work and 3737 construction.
The record had 739 lines and 1995002 bytes. It was not kept.
```

```sh
python3 docs/start/stream-loop.py ../loom-linux docs/start/edition-4/power-3.json
```

```text
Result: 710113
Paid in all: 74931 work and 15306 construction.
The record had 50007 lines and 463453739 bytes. It was not kept.
```

About the same work, 4 times the construction, 67 times more lines, and some ten seconds instead of a moment. The program for edition 3 has 4428 rules, made by a script. In other runs, whose files aren't here, it paid 6 % less work than edition 4 at 34 digits, and a program with 144 rules paid three times as much. [Program 16](../../examples/16-proth-prime/README.md) needs one such power to show that a number of 50 decimal digits is prime. Another author wrote that program. We cut its power out and ran it on the numbers above (that file isn't here either): 69428 work and 1016 lines, a little less work and a third more lines.

## 3. All inputs together

A *sorting network* is a fixed plan of comparisons that should put any numbers in order. [Program 18](../../examples/18-sorting-network/README.md) says whether it does so for every input. If not, it gives an input that fails. It needs no *certificate*, that is, no facts found by somebody else that it then checks. Nor does the program for edition 3 below.

Here are 8 wires and 19 comparisons, first on edition 4. The first line only writes the start:

```sh
python3 examples/run.py 18-sorting-network --input examples/18-sorting-network/wires-8.json --prepare --records my-net
python3 docs/start/stream-loop.py ../loom-linux my-net/18-sorting-network-wires-8.start.json
```

```text
Result: sorting.0(⟨⟩)
Paid in all: 176876 work and 22206 construction.
The record had 11090 lines and 35026584 bytes. It was not kept.
```

```sh
python3 examples/18-sorting-network/case-by-case.py examples/18-sorting-network/wires-8.json my-cases.json
python3 docs/start/stream-loop.py ../loom-linux my-cases.json
```

```text
Result: sorting.0(⟨⟩)
Paid in all: 52638 work and 3024 construction.
The record had 34592 lines and 136859612 bytes. It was not kept.
```

Edition 3 pays less than a third of the work and writes 3 times more lines. Each `and` and `or` of edition 4 acts on all 256 inputs of zeros and ones at once, and these are enough. At 12 wires the difference grows both ways: a tenth of the work, 11 times more lines. If a network doesn't sort, edition 3 often finds that out sooner and wins in both.

## Where edition 4 doesn't help

- **Digit by digit.** If a program must look at every digit anyway, a chain of digits is cheaper, and edition 3 has that. The same holds for a place in a table.
- **Yes and no.** To join two answers 0 or 1 by `and` costs more than an if-then-else, which is free in both editions.
- **Less work in general.** Except for sentence 1 we know no proof that edition 3 must pay more. Somebody may find a cheaper program.
- **Speed.** Any algebra system does all this in a moment. Loom is for those who want the exact price and the record of each step.

## What an answer rests on

For programs 16, 17 and 18 it has been [proved](../../reference/lean/E4-shelf/README.md), with the proof checker Lean, that a yes is right. For 18 a no is proved right too, and for 19, which counts primes, every answer. Sentence 1 above has only a proof by hand. This holds if the program is run by the rules of edition 4 as they are written down in Lean; that the evaluator follows them has been tested, not proved.

The answer 0 in 16 and `truth.0(⟨⟩)` in 17 only reject the certificate. In 18 `truth.0(⟨⟩)` says that the input isn't a network. The programs in `edition-4/` have been tested, not proved.

Next: [a shelf of small programs](../../examples/README.md).
⟦/⟧