# 1 + 2 + … + n

The definition `sum` calls itself. For 0 it gives 0. Otherwise it computes n − 1, calls itself with that, and adds n to what comes back. For 3 the calls come back with 0, 1, 3 and 6.

Try 2: the answer is 3. A large n uses up the allowance, and the run stops.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 0` | 30 work and 2 construction |
| [input-2.json](input-2.json) | `Result: 6` | 276 work and 18 construction |

```sh
python3 examples/run.py 03-recursive-sum
```

The answer and the price are proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
