# How many primes are below N?

You give a number N and get how many primes are **below** it: for 30 the answer is 10. N itself doesn't count, so 29 gives 9. There is no certificate: this program computes its answer itself.

It is the sieve of Eratosthenes, about 2200 years old. Write down the numbers from 2 to N − 1. Take p = 2, let it stand, and strike out its multiples from p · p on. Go to the next number that still stands, p = 3, and do the same. Stop when p · p reaches N. What still stands is prime.

**One number is the whole list.** Written in binary, its digit at place k is 1 while k stands, counted from the right and from 0. For N = 10, after the last strike:

```text
place   9 8 7 6 5 4 3 2 1 0
digit   0 0 1 0 1 0 1 1 0 0      7, 5, 3 and 2 stand
```

The multiples of p are marked in a second long number. It starts with one mark. A copy shifted by p places is added to it, then a copy of both shifted by 2p, then by 4p: 1 mark, 2, 4, 8, always p places apart. Ten rounds make a thousand marks. Then all marked places are struck out at once. Loom's edition 4 has the operations for this. At the end the digits 1 are counted, again many at a time.

For every N it is [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean: if a run of this program returns an answer, the answer is right. That holds if it is run by the rules of edition 4 as they are written down there; that the evaluator follows them, and the programs for edition 3, were tested, not proved.

**What that gains, and what not.** [edition-3](edition-3/program.json) has a second program for the same question. It goes through the odd numbers one by one, without the new operations. *Work* is the price of the effort, and there the program for edition 3 is **cheaper**: an operation on a long number pays for all its digits. But every run writes a *record* with about one line for each step, and with the long number the record is shorter, from about N = 30 on:

| N | Primes | This program | The one for edition 3 |
|---|---|---|---|
| 30 | 10 | 10984 work, 631 lines | 2150 work, 761 lines |
| 300 | 62 | 175020 work, 1976 lines | 21314 work, 13700 lines |
| 4000 | 550 | 3403024 work, 5365 lines | 545471 work, 435556 lines |

Both programs of the table are by the same author. If you know beforehand that N stays below 4096, a program with all these answers written in it pays 15 work for N = 300: a value that stands in the program costs 1 work, however large it is.

To try your own N, copy `input-1.json` of this folder to `my-input.json` in the folder `LoomLang`, put your number in place of 30, and type `python3 examples/run.py 19-primes-below --input my-input.json`. If the input is something else, such as `[1, 2]`, the result is `option.0(⟨⟩)`, Loom's sign for "nothing".

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 10` | 10984 work and 1571 construction |
| [input-2.json](input-2.json) | `Result: 62` | 175020 work and 39657 construction |

```sh
python3 examples/run.py 19-primes-below
python3 examples/run.py 19-primes-below/edition-3
```

Back to [the shelf](../README.md).
