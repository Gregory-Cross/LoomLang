# The first rule that fits

For `option.1(v)` the answer is v, and for anything else it is 0.

`pick` is a definition by two rules, tried in order. The first fits `option.1` and calls its content `v`. The second fits everything. Matching costs nothing.

Try 8 as the payload of the first input. The answer is 8.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 7` | 4 work and 0 construction |
| [input-2.json](input-2.json) | `Result: 0` | 4 work and 0 construction |

```sh
python3 examples/run.py 05-first-rule
```

The answer and the price are proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
