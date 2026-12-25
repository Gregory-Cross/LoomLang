# A difference that must exist

The input is a pair [a, b]. The answer is a − b, and if b is larger, the run ends in a failure.

`sub` alone gives 0 for 3 − 5, and nobody could tell this 0 from that of 5 − 5. So the program compares first and gives the answer of `compare` to the definition `minus`, which has two rules: one for equal and one for greater. For less there is no rule. The run ends with [`No rule fits:`](../../docs/start/ENDINGS.md#no-rule-fits), and names the definition and what it was called with:

```text
{"arguments":["order.0(⟨⟩)",3,5],"definition":"minus"}
```

A failure is neither a result nor a stop. More allowance doesn't help: the program itself has no answer here. What was done before it is paid, also the call. Compare [05](../05-first-rule/README.md), where the last rule takes everything.

Try `[5, 5]`: the answer is 0, and this 0 is a real difference.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 2` | 75 work and 4 construction |
| [input-2.json](input-2.json) | `No rule fits:` | 41 work and 2 construction |

```sh
python3 examples/run.py 07-exact-difference
```

What comes back, when the run fails, and the price are proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
