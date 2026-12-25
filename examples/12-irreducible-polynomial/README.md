# Two kinds of certificate that a polynomial has no factors

`answer.1(⟨⟩)` or `answer.2(⟨⟩)` means: the polynomial of the question isn't a product of two polynomials of lower degree with fractions as coefficients. The number says which kind of certificate was used. Coefficients are written from the constant upwards, and the last one is 1.

The program takes only the primes 2, 3, 5 and 7, only the shifts 0 and 1, and for kind 2 only degrees up to 6. Any other certificate is rejected, also a right one. Some certificates of kind 2 within these limits still give `No answer:`, because the record grows too long, for example x⁴ + x + 2 modulo 3.

**Kind 1, Eisenstein's test.** For x² + 2, written `[2, 0, 1]`, the certificate is the prime 2: it divides every coefficient but the last, and 4 doesn't divide the constant. `shift` is a number s, 0 or 1: the test is made after x is replaced by x + s. Here s is 0.

**Kind 2, factors modulo primes.** For each prime the certificate gives the factors of the polynomial modulo that prime, each written like the polynomial, with coefficients from 0 to p − 1 and 1 as the last. A factor that occurs twice is written twice. It is accepted if no degree of a proper factor is possible for all the primes at once. Often one prime is enough. The second input is 1 − 7x² + 3x³ + x⁴.

- Modulo 2 it is (x + 1)(x³ + x + 1), with factors of degree 1 and 3 that can't be split further.
- Modulo 3 it is (x² + 1)², with degrees 2 and 2.

If the polynomial had a factor over the fractions, it would have one of degree 1 or 2. Degree 1 is impossible modulo 3, and degree 2 is impossible modulo 2. This polynomial has factors modulo every prime, because its discriminant is a square, 183², so no single prime could do. The program also checks that the factors multiply to the polynomial and can't be split.

Try 4 in place of the constant 2 in the first input. Now 4 divides the constant, and the answer is 0: not shown. x² + 4 has no factors all the same.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: answer.1(⟨⟩)` | 2897 work and 234 construction |
| [input-2.json](input-2.json) | `Result: answer.2(⟨⟩)` | 54074 work and 4657 construction |

```sh
python3 examples/run.py 12-irreducible-polynomial
```

That a yes is right is proved for every input, by the written rules of [edition 3](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem) and of [edition 4](../../reference/lean/E4-shelf/README.md#from-a-program-to-its-theorem), in Lean, a program that checks proofs.

Back to [the shelf](../README.md).
