# A short certificate that a number is prime

`1` means: n is prime. `0` means only that the certificate was rejected: n may be prime all the same.

The input is four numbers ⟨n, k, e, a⟩. The program checks that n = k·2^e + 1 with e ≥ 1, k odd and 0 < k < 2^e, that 0 < a < n, and that a^((n−1)/2) leaves the remainder n − 1 when divided by n. It needs one power, by squaring and multiplying, each product taken modulo n. Program 08, the other prime program of the shelf, takes any prime, but needs a whole tree of certificates.

Why that is enough (Proth's theorem): let p be a prime that divides n. Modulo p, a^((n−1)/2) is −1 and a^(n−1) is 1. Take the least d with a^d = 1 modulo p: it divides n − 1 but not (n − 1)/2, so 2^e divides d, and d divides p − 1 (Fermat). So every such p is above 2^e. If n were not prime, it would have such a p with p² ≤ n, but (2^e + 1)² > k·2^e + 1 = n since k < 2^e. That k is odd only makes the form unique; the proof doesn't need it.

17 = 1·2^4 + 1 and 3^8 = 6561 = 385·17 + 16, so ⟨17, 1, 4, 3⟩ gets `1`. Try ⟨17, 1, 4, 2⟩: 2^8 = 256 = 15·17 + 1, so `0`.

Only primes of this form can be shown: 3, 5, 13, 17, 41, 97, …, not 7 or 11. (9 and 25 have the form and aren't prime.) Write 17 as 1·2^4 + 1, not as 2·2^3 + 1, since k must be odd. If n is prime, half of all a between 1 and n − 1 work: those that aren't a square modulo n. `find.py` tries a = 2, 3, 4, … for you: `python3 examples/16-proth-prime/find.py 1 4` prints the input for 17.

The first input is a prime of 50 digits, 933·2^153 + 1, with a = 5. The second is 97 = 3·2^5 + 1 with a = 2. It is rejected, and 97 is still prime: 2^48 leaves 1, not 96. a = 5 works.

[digits-100.json](digits-100.json) has a prime of 100 digits, 939·2^319 + 1. This run takes some ten seconds and ends with `Result: 1`:

```sh
python3 examples/run.py 16-proth-prime --input examples/16-proth-prime/digits-100.json
```

The program asks for edition 4 (profile `a4-pair`). Proved in Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)): if a run answers `1`, then n is prime, whatever the input and the allowance, and also if the run may be interrupted; every input that passes these checks gets `1`, if the allowance is large enough, and no other does; and a formula gives the exact price of every input (`allowance` in `Shelf4/Proth/Cost.lean`; it is long). That the evaluator follows the rules as they are written down there has been tested, not proved.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 1` | 9163534 work and 119983 construction |
| [input-2.json](input-2.json) | `Result: 0` | 3720 work and 273 construction |

```sh
python3 examples/run.py 16-proth-prime
```

Back to [the shelf](../README.md).
