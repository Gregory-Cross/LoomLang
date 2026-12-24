<!-- PROPOSED. A copy of the page in patches/03-page.patch; the owner decides whether it appears. Links hold only at docs/start/EDITION-4.md. -->
# What edition 4 is good for

*Why seven more operations, and what do they change?*

In Loom every step has a price given by an exact rule: longer numbers cost more. Every run writes a **record**, a file with about one line for each step and what was paid. *Work* pays for effort, *construction* for new values. An *edition* is one set of operations and prices. Edition 3 can add, subtract and compare whole numbers. Edition 4 also has the product, the division with remainder, two shifts, and `and`, `or`, `xor` on binary digits. The old operations keep their prices.

Each of the seven could be put together from the old ones before. Now it is one step instead of many. **So products and divisions of long numbers cost less, and records get shorter.**

To try it you need Linux and the evaluator, the program that runs Loom: [page 1](RUN.md#the-reference-evaluator-on-linux) builds it in the folder `loom-linux` beside `LoomLang`. Type everything in `LoomLang`.

## Long numbers

To show that a number n is prime, somebody gives a *certificate*, a few numbers from which it follows, and a program checks them by raising numbers to large powers. That takes many products and divisions. Here is a certificate for a prime of 10 digits, first on edition 4:

```sh
python3 examples/run.py 16-large-prime --input examples/16-large-prime/digits-10.json --prepare --records my-e4
python3 docs/start/stream-loop.py ../loom-linux my-e4/16-large-prime-digits-10.start.json
```

```text
Result: prime.0(⟨⟩)
Paid in all: 251714 work and 13377 construction.
The record had 6661 lines and 16910142 bytes. It was not kept.
```

`prime.0(⟨⟩)` is the yes. The name `prime` says it; the 0 doesn't mean no. The second command counts the record instead of storing it. Now the same certificate on edition 3. Program 08 makes the same checks, but builds products and divisions from additions. This takes some ten seconds:

```sh
python3 examples/run.py 08-prime-proof-tree --input examples/16-large-prime/digits-10.json --prepare --records my-e3
python3 docs/start/stream-loop.py ../loom-linux my-e3/08-prime-proof-tree-digits-10.start.json
```

```text
Result: prime.0(⟨⟩)
Paid in all: 2329127 work and 240249 construction.
The record had 149019 lines and 455864497 bytes. It was not kept.
```

Edition 4 pays about a ninth of the work, and its record has 22 times fewer lines. It also checks a prime of 100 digits, for 289,963,966 work and in about half a minute on our machine: [program 16](../../examples/16-large-prime/README.md) has the command.

These primes were chosen so that a certificate is easy to find. It needs all prime factors of n − 1, and for most numbers of 100 digits nobody can find them. The program only checks.

## Whole rows of 0s and 1s

A row of 0s and 1s can be written as one number. Then one `xor` adds two rows, where 1 + 1 is 0. [Program 17](../../examples/17-rows-as-numbers/README.md) checks a certificate that 64 equations with 64 unknowns, all in 0 and 1, have no solution:

```sh
python3 examples/run.py 17-rows-as-numbers
```

For its `input-2.json` it answers `linear.1(⟨⟩)`. That is the yes to the claim "there is no solution". It pays 49,724 work, and the record has 4,644 lines. We also wrote a program for edition 3 that takes the digits one at a time. Its record has 20,342 lines, but it pays only 20,702 work. The page of program 17 has the command. So here edition 4 gains a shorter record, **not** less work.

## Where edition 4 doesn't help

- **Digit by digit.** If a program must look at every digit anyway, for example to count the 1s in a row, keeping the row as one number costs more: each step pays for the whole number.
- **Yes and no.** To join two answers 0 or 1 by `and` costs more than an if-then-else, which is free in both editions and can stop at the first no.
- **Speed.** Any algebra system does all this in a moment. Loom is for those who want the exact price and the record of each step.

## What an answer rests on

- **Yes.** For programs 16 and 17 it has been proved, with the proof checker Lean, that a yes is always right, if the program is run by the rules of edition 4 as they are written down in Lean. These proofs aren't in this folder yet. That the evaluator follows the rules has been tested, not proved.
- **No.** The answer `truth.0(⟨⟩)` only rejects the certificate. The number may still be prime, and the equations may still have no solution.
- **The record.** A script here checks its sums, no more. To compare a whole record you run the program again; nothing here checks one faster. [Read the record](RECORD.md#what-you-can-check) says what that shows.

Next: [a shelf of small programs](../../examples/README.md).
