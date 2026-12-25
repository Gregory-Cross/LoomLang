# Check a double

The input is a pair [n, q]. The answer is `truth.1(⟨⟩)` if n = 2q, and `truth.0(⟨⟩)` if not.

The program adds q to itself and compares the sum with n. It doesn't look for a better q. So `truth.0(⟨⟩)` for `[6, 2]` rejects the 2; it doesn't say that 6 is odd.

Try `[5, 3]`. The answer is `truth.0(⟨⟩)`: 6 isn't 5, though 5 is smaller than 6.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: truth.1(⟨⟩)` | 80 work and 5 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 80 work and 5 construction |

```sh
python3 examples/run.py 06-check-a-double
```

For every input the answer is proved to be right, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
