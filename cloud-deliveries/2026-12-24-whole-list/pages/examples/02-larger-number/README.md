# The larger number

For a number x the answer is the larger of x and 6.

`compare` gives a case of `order`. Only `order.0`, less, takes the branch with the 6; the other branch reads x. The branch that isn't chosen isn't run and costs nothing.

Try 6. ⟦!9⟧The answer is still 6, but the price is another one: comparing two numbers with the same number of binary digits costs more.⟦/⟧⟦9⟧The answer is still 6, for 40 work. Of these, 6 are extra, because comparing two numbers costs more if both have the same number of binary digits.⟦/⟧

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 6` | 29 work and 2 construction |
| [input-2.json](input-2.json) | `Result: 9` | 35 work and 2 construction |

```sh
python3 examples/run.py 02-larger-number
```

⟦6⟧The answer and the price are proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

⟦/⟧Back to [the shelf](../README.md).
