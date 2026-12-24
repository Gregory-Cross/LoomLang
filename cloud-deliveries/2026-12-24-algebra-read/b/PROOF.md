# Is the evidence enough? My own page

INFERENCE, a proof on paper. The program in Lean's words is another matter: see README.md. I had seen the author's PROOF.md before I wrote this, since both lay in one folder; the order of the argument is mine.

f has whole coefficients, last one 1, degree n ≥ 1. *Can be split* means: f = g·h with fractions as coefficients and both degrees at least 1.

**Down to whole numbers.** Let f = g·h with fractions, degrees k and n−k. Multiply g and h by whole numbers so that they become whole and primitive (no prime divides all coefficients): c·f = G·H. A product of primitive polynomials is primitive: if a prime p divided all of G·H, take in G and in H the first coefficient that p doesn't divide; the coefficient of G·H at the sum of the two places is their product plus multiples of p, so p doesn't divide it. f is primitive, as its last coefficient is 1; so c = ±1. The last coefficients of G and H multiply to ±1, so each is ±1, and by changing signs both are 1. **So f = G·H with whole coefficients, last ones 1, and the same degrees.** For every prime p this can be read modulo p, and no degree falls.

**1. A product.** The program wants f = g·h, coefficient by coefficient, and that g and h are whole, end in 1, and have at least two coefficients. Then both degrees are positive, and f can be split. Nothing else is needed. What it refuses though it is right: factors that end in −1, or in fractions. By the paragraph above there is then always a pair that it takes.

**2. Eisenstein, with a shift s.** Put F(x) = f(x+s). F can be split exactly if f can (shift back), its degree is n and its last coefficient 1. The program wants: p is 2, 3, 5 or 7; p divides every coefficient of F but the last; p² doesn't divide F(0). Suppose F = G·H as above. Modulo p, G·H = xⁿ. If G had a constant that isn't 0 modulo p, take the first place j where H isn't 0 modulo p; there G·H isn't 0, so j = n, more than the degree of H, which isn't possible. So p divides G(0), and likewise H(0), and p² divides F(0). Contradiction.

**3. Degrees modulo primes.** For each row (p; q₁, …, q_r) the program wants: p is one of the four; r ≥ 1; each q_i has coefficients from 0 to p−1, ends in 1, has degree at least 1, and no polynomial that ends in 1, of a degree from 1 to half of its own, divides it (all are tried); the product of the q_i is f modulo p. It says yes if for each k from 1 to n/2 some row has no choice of its q_i whose degrees add up to k. Suppose f = G·H, and let k ≤ n/2 be the smaller degree. In each row, split G and H modulo p into parts that can't be split. Modulo a prime this can be done in one way only (division with remainder works there), so the parts of G are some of the q_i, each as often as it occurs, and their degrees add up to k. So no row excludes k. Contradiction.

**Where a careless check would say yes to something false**, and what the program does: p = 4 for x² − 4 and p = 9 for x² − 9 (only four primes are taken); 2x² + 3x + 1 modulo 2, where the degree falls (the last coefficient must be 1); x² − 1 modulo 3 given as one part (each part is tried); a factor 1 (two coefficients at least); a list with a zero at its end (refused).

**The other way round it says nothing.** x⁴ − 10x² + 1 can't be split, and no evidence of kinds 2 and 3 exists for it, whatever primes and shifts one allows. Kind 3: modulo every prime it has a factor of degree 2, or two of degree 1. Kind 2: if p works for a shift, then F = xⁿ modulo p, so f = (x−s)⁴ modulo p; comparing coefficients, 4s = 0 and 6s² = −10 modulo p, so p = 2 or (s = 0) p = 5; modulo 5 the constant 1 isn't 0; for p = 2, s must be odd, and f(s) = s⁴ − 10s² + 1 is −8 modulo 16, so 4 divides it. This last step, that no shift at all helps, isn't in the author's page.

## The author's page, compared

- His proofs of the three kinds are right, and so is the proof that x⁴ − 2(a+b)x² + (a−b)² can't be split and yet splits modulo every prime. I went through his cases one by one: u = 0 gives 16ab, not a square; else u² = 4a or 4b. For a prime that divides a, a is 0 and so a square, which his first case covers. Modulo 2 it is (x² + a − b)², which leaves degree 2.
- His bound for whole roots, |z| ≤ M with M the largest coefficient in absolute value, is right, also for M = 0.
- He writes "one or two rows". The program takes any number of rows from one on, and the same prime twice. Harmless, but the page should say what the program does.
- He calls Eisenstein's proof one by "the lowest nonzero places"; it needs that modulo p a product of two numbers that aren't 0 isn't 0. He says so.
- His Lean file proves small facts about lists of degrees. It says nothing of the program. **He doesn't mention that for program 12 the shelf already has a theorem on every input**, `irreducibleRun`, which covers kinds 2 and 3 completely, with Gauss's lemma and the unique parts modulo p proved, not cited.
- His page does say that 0 is "nothing shown, not a factorization, and not opposite of the claimed statement", and gives x⁴ − 10x² + 1 as an example.
