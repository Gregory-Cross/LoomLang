# Do two circuits always say the same?

`circuit.0(⟨⟩)` means: the two circuits agree on every input. `circuit.1(j)` means: they don't, and j is an input on which they differ: line i carries binary digit i of j, counted from the right and from 0.

Add two numbers of three binary digits. Is there a carry at the end, that is, is the sum 8 or more? At school the carry goes from place to place, and each place waits for the one before. With 64 places that is a long wait. A fast adder asks each place, all at the same time, whether it makes a carry (both digits are 1) and whether it passes one on (at least one is 1). Then it looks at every way to a last carry side by side: the highest place makes one; or the middle makes one and the highest passes it on; or the lowest makes one and both others pass it on. [input-1.json](input-1.json) has both, and the answer is that they agree on all 64 inputs.

In [input-2.json](input-2.json) one gate of the fast circuit is wrong: a carry from the lowest place is handed to the highest without a look at the middle one. On 62 of the 64 inputs that makes no difference. The answer is `circuit.1(13)`. 13 is 001101 in binary; its three digits from the right are the first number, 101, which is 5, and the next three the second, 001, which is 1. The sum is 6, there is no carry, and the wrong circuit reports one. (The only other such input is 41, which is 1 + 5.)

An input is `[n, A, B]`. It stands in the file under `data`; `grant` is the allowance, W for work and C for construction. A circuit is a list of gates `[kind, a, b]`: kind 0 is *and*, 1 *or*, 2 *exclusive or*, 3 *not*, which takes one line and names it twice. There is at least one input line; these lines have the numbers 0 to n − 1, and each gate writes the next line. It may read any line before its own. The last line is what the circuit says; without gates that is the last input line. Anything else that the edition lets in, such as a gate that reads a later line, gets `truth.0(⟨⟩)`, which says nothing about circuits.

## All inputs at once, and what that costs

The program puts the values of a line for all inputs into one long number, one binary digit for each input. A gate is then one operation on two such numbers. In the end the two last lines must be the same number; if not, a digit in which they differ is the j of the answer.

Each further input line doubles the number of inputs, and the length of the numbers. We compared "are all lines 1?" with a circuit that always says 0. They differ on one input only, the last, so that a test with some inputs chosen by chance would nearly always miss it. The *record* is the list of steps that a run writes:

| Input lines | Inputs | Work | Record | Time |
|---:|---:|---:|---:|---:|
| 8 | 256 | 72380 | 14 MB | 0.4 s |
| 10 | 1024 | 260628 | 19 MB | 0.6 s |
| 12 | 4096 | 1100834 | 25 MB | 2 s |
| 14 | 16384 | 4908780 | 34 MB | 10 s |
| 16 | 65536 | 22053327 | 52 MB | 107 s |

For this pair `run.py` answers up to 13 lines, if you raise W and C to 10000000; at 14 the numbers have more than the 4300 decimal digits that Python reads. For the last two rows we ran the evaluator without it. The record grows with the gates too, and `run.py` ends a run whose record reaches 64 MiB (`No answer: stdout-cap`): in our trials with 13 lines two circuits of 15 gates each went through, and with 20 gates each some pairs did and some didn't. For larger ones add `--prepare --records my-circuits` to the command, with a new folder, and give the start in it to `docs/start/stream-loop.py`, as on the page of [program 18](../18-sorting-network/README.md). An adder for numbers of 64 digits has 128 input lines. Tools for that don't go through all inputs; this program shows what the question means, not how industry answers it.

## What is proved

With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), if the program is run by the rules of edition 4 as they are written down there, for any number of gates and of input lines from 1 on: with `circuit.0` the last lines agree whatever the input lines carry; with `circuit.1(j)` they differ on j; and every right question gets one of the two, if the allowance is large enough. So here a no is as good as a yes. That the evaluator follows the rules has been tested, not proved.

The first 17 of the program's 24 definitions are those of [program 18](../18-sorting-network/README.md), and so are the proofs about them. Some of them aren't used here.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), school and fast | `Result: circuit.0(⟨⟩)` | 49774 work and 5177 construction |
| [input-2.json](input-2.json), with the wrong gate | `Result: circuit.1(13)` | 52551 work and 5488 construction |

```sh
python3 examples/run.py 22-circuits
```

**Your own circuits:** copy `input-1.json`, change the gates and add `--input` with your file. Try to find the wrong sum yourself before you run it.

Back to [the shelf](../README.md).
