# A certificate that a number is prime

`prime.0(⟨⟩)` means: the n of the question is prime.

The certificate is a tree. For n = 7 it gives g = 3 and the factors 2 · 3 of n − 1. g must lie between 1 and n. Each row has a prime q, how often it divides n − 1 (k), the exponent t = (n − 1)/q, and a certificate that q is prime. The rows stand in rising order of q and hold every prime factor of n − 1. The tree ends at 2, whose certificate is `{"leaf": true}`.

The program checks that the powers q^k multiply to n − 1, that g^(n−1) is 1 modulo n, and that g^t isn't, for each row. Modulo 7: 3^6 is 1, 3^3 is 6, 3^2 is 2. If all this holds, the powers of g run through n − 1 different numbers, so none of 1, 2, …, n − 1 has a factor in common with n, and n is prime.

In the second input the first t is 2 instead of 3. The certificate is rejected, and 7 is still prime.

Try 8 in place of 7: not shown.

This is a check for small numbers. The certificate for 1009 is right too, but the run gives `No answer:`, because its record grows past the limit of `examples/run.py`.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: prime.0(⟨⟩)` | 8626 work and 630 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 1124 work and 86 construction |

```sh
python3 examples/run.py 08-prime-proof-tree
```

That a yes is right is proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

Back to [the shelf](../README.md).
