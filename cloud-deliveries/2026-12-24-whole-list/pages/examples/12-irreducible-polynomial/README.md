⟦!9⟧# Two kinds of certificate that a polynomial has no factors⟦/⟧⟦9⟧# Evidence that a polynomial has no factors, or that it has⟦/⟧

⟦!9⟧`answer.1(⟨⟩)` or `answer.2(⟨⟩)` means: the polynomial of the question isn't a product of two polynomials of lower degree with fractions as coefficients. The number says which kind of certificate was used. Coefficients are written from the constant upwards, and the last one is 1.⟦/⟧⟦9⟧Can an angle of 60° be divided into three equal parts with ruler and compass? Only if x³ − 3x − 1 can be split into two polynomials of lower degree with fractions as coefficients: one of its roots is 2·cos 20°, and a length that ruler and compass can make has a degree of 1, 2, 4, 8 and so on. The [third input](input-3.json) shows that x³ − 3x − 1 can't be split. (The step from there to ruler and compass is a theorem of algebra that this program doesn't check.)⟦/⟧

⟦!9⟧The program takes only the primes 2, 3, 5 and 7, only the shifts 0 and 1, and for kind 2 only degrees up to 6. Any other certificate is rejected, also a right one. Some certificates of kind 2 within these limits still give `No answer:`, because the record grows too long, for example x⁴ + x + 2 modulo 3.⟦/⟧⟦9⟧You hand in the polynomial and the evidence. The program doesn't search: it checks. Coefficients are written from the constant upwards, and the last one is 1: x³ − 3x − 1 is `[-1, -3, 0, 1]`. For the whole form of a question, copy one of the inputs below; `W` and `C` in it say how much the run may pay.⟦/⟧

⟦!9⟧**Kind 1, Eisenstein's test.** For x² + 2, written `[2, 0, 1]`, the certificate is the prime 2: ⟦/⟧⟦9⟧| Answer | It means |
|---|---|
| `answer.1(⟨⟩)` or `answer.2(⟨⟩)` | the polynomial isn't a product of two polynomials of lower degree with fractions as coefficients. The number says which kind of evidence was used: 1 for Eisenstein's test, 2 for factors modulo primes |
| `answer.0(⟨⟩)` | it is the product of the two polynomials that you handed in. It doesn't say that these can't be split further |
| `0` or `option.0(⟨⟩)` | **not shown**: this evidence didn't pass. Don't mix up `0` with `answer.0(⟨⟩)`. That doesn't mean that the polynomial has factors |

Everything is about fractions. x² − 2 has no factors here, though it is (x − √2)(x + √2).

**Kind 1, Eisenstein's test** (`"claim": "eisenstein"`). For x² + 2 the evidence is the prime 2: ⟦/⟧it divides every coefficient but the last, and 4 doesn't divide the constant. `shift` is a number s, 0 or 1: the test is made after x is replaced by x + s. Here s is 0.

⟦!9⟧**Kind 2, factors modulo primes.** For each prime the certificate gives the factors of the polynomial modulo that prime, each written like the polynomial, with coefficients from 0 to p − 1 and 1 as the last. ⟦/⟧⟦9⟧**Kind 2, factors modulo primes** (`"claim": "mod"`). *Modulo 2* means that only the remainders of the coefficients by 2 count. For each prime you give the factors of the polynomial modulo that prime, each written like the polynomial, with coefficients from 0 to p − 1 and 1 as the last. ⟦/⟧A factor that occurs twice is written twice. ⟦!9⟧It is accepted if no degree of a proper factor is possible for all the primes at once. Often one prime is enough. The second input is 1 − 7x² + 3x³ + x⁴.⟦/⟧⟦9⟧x³ − 3x − 1 is x³ + x + 1 modulo 2, and that has no factors at all, so one prime with one factor is enough: `[1, 1, 0, 1]`.

Sometimes it takes two primes. The second input is x⁴ + 3x³ − 7x² + 1.⟦/⟧

- Modulo 2 it is (x + 1)(x³ + x + 1), with factors of degree 1 and 3 that can't be split further.
- Modulo 3 it is (x² + 1)², with degrees 2 and 2.

⟦!9⟧If the polynomial had a factor over the fractions, it would have one of degree 1 or 2. ⟦/⟧⟦9⟧If the polynomial had a factor over the fractions, it would have one of degree 1 or 2, with whole coefficients and 1 as the last (Gauss's lemma), so also modulo each prime. ⟦/⟧Degree 1 is impossible modulo 3, and degree 2 is impossible modulo 2. ⟦!9⟧This polynomial has factors modulo every prime, because its discriminant is a square, 183², so no single prime could do. ⟦/⟧⟦9⟧No single prime could do here: this polynomial has factors modulo every prime, because its discriminant is a square, 183². ⟦/⟧The program also checks that the factors multiply to the polynomial and can't be split.⟦9⟧

**A product** (`"claim": "product"`). The fourth input is x⁴ + 4. It has no real root, and yet it is (x² − 2x + 2)(x² + 2x + 2). The evidence is these two, `"factors": [[2, -2, 1], [2, 2, 1]]`. Each must end in 1 and have at least two coefficients.

**When there is no evidence.** Every polynomial that has factors has evidence for it. The other way round this fails: x⁴ − 10x² + 1 has no factors, but modulo every prime it has some of degree 2 or 1, and Eisenstein's test doesn't fit either. So you will always get "not shown" for it.⟦/⟧

Try 4 in place of the constant 2 in the first input. Now 4 divides the constant, and the answer is 0: not shown. ⟦!9⟧x² + 4 has no factors all the same.⟦/⟧⟦9⟧x² + 4 has no factors all the same. (Modulo 3 it is x² + 1; so hand in kind 2.)

**Limits.** The program takes only the primes 2, 3, 5 and 7, only the shifts 0 and 1, and for kind 2 only degrees up to 6. Of 400 polynomials of degree 3 drawn with coefficients from −100 to 100, 391 had no factors, and for 83 % of these there is evidence that it takes.

*Work* pays for effort, *construction* for new values:⟦/⟧

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: answer.1(⟨⟩)` | 2897 work and 234 construction |
| [input-2.json](input-2.json) | `Result: answer.2(⟨⟩)` | 54074 work and 4657 construction |
⟦9⟧| [input-3.json](input-3.json) | `Result: answer.2(⟨⟩)` | 17054 work and 1476 construction |
| [input-4.json](input-4.json) | `Result: answer.0(⟨⟩)` | 14234 work and 1255 construction |
⟦/⟧
```sh
python3 examples/run.py 12-irreducible-polynomial
```

⟦6&!9⟧That a yes is right is proved for every input, by the written rules of [edition 3](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem) and of [edition 4](../../reference/lean/E4-shelf/README.md#from-a-program-to-its-theorem), in Lean, a program that checks proofs.

⟦/⟧⟦9⟧For x² or x³ with a small constant there is a shorter way, without evidence: a root must divide the constant, so try its divisors. For x³ + x + 1000003 it takes a thousand divisions to find these divisors, while the evidence costs hardly more than for x³ + x + 1. Beyond degree 3 a polynomial can split without a root.

Large questions end in `No answer:`, because the record grows too long, for example x⁵ − x − 1 modulo 3.⟦7⟧ [Compiled](../../docs/start/COMPILE.md) it runs through.⟦/⟧

That each of the three yes means what stands here is proved for every input, by the written rules of [edition 3](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem) and of [edition 4](../../reference/lean/E4-shelf/README.md#from-a-program-to-its-theorem), in Lean, a program that checks proofs.

⟦/⟧Back to [the shelf](../README.md).
