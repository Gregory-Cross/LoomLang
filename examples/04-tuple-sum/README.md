# The sum of a tuple

The program adds the numbers in a tuple of any length.

`walk` gets the tuple and a position i, counted from 0. When i is the length, it gives 0. Otherwise it takes the number at i, walks on from i + 1, and adds the two. So the empty tuple gives 0, and `[2, 5, 2]` gives 9: a value that stands twice counts twice.

Try `[2, 4, 2]`: the answer is 8.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 0` | 33 work and 3 construction |
| [input-2.json](input-2.json) | `Result: 9` | 325 work and 30 construction |

```sh
python3 examples/run.py 04-tuple-sum
```

The answer and the price are proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
