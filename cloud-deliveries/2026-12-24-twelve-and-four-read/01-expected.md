# Expected, before opening a proof

Written 2026-12-24T11:02:21Z. SOURCE for how it was made: I had read `examples/12-irreducible-polynomial` (page, `program.json` printed as text, both inputs), the pages and `Shelf/Meaning.lean` of the base's proof folder, and the Lean text of edition 4. Of the three packages I had seen only the file names and sizes. Everything below is PROPOSED: what I would want.

## A. Program 12

**What the program does** (read by me): the input is ⟨f, claim.i(c)⟩. f is a nested list ⟨a0, ⟨a1, … ⟨⟩⟩⟩ of whole numbers, a number being `zrow.0(n)` = n or `zrow.1(n)` = −n−1. `f_monic` lets in only lists without a zero at the end, with at least two places, with 1 at the end. So constants, leading coefficients other than 1 and zeros at the end never get a yes. `answer.0` isn't a yes: it says that f **is** a product.

**Definitions**
1. Polynomials with rational coefficients. No Mathlib here, so by hand: a list or a function with finite support, *equality as polynomials* (zeros at the end don't count), product by convolution, degree or "is a constant".
2. Rational numbers must be a real field: Lean core's `Rat`, or whole-number polynomials with a multiplier k ≠ 0 and k·f = g·h, with the bridge proved.
3. **Irreducible over Q**: f isn't 0, f isn't a constant (a unit), and whenever f = g·h then g or h is a non-zero constant. Not enough: "no two *monic* factors", "no two factors with *whole* coefficients" (without Gauss's lemma), "no factors of lower degree" for lists whose length is taken as the degree.
4. The reading of the input: value → whole numbers → polynomial, one to one with what the page says.

**Theorems**
1. `soundRun`: for every schedule, input, allowance: if a run returns `answer.1(⟨⟩)` or `answer.2(⟨⟩)`, the input is ⟨f, c⟩, f codes a list of whole numbers, and the polynomial is irreducible over Q. No assumption on the certificate.
2. Two examples of the kernel: input-1 and input-2 with the shelf's prices, as controls that the yes happens.
3. Controls of the definition: x²+2 irreducible; x²−1, a constant, 0 and 2 not; 2x+2 *is* irreducible over Q; [−1,0,1,0,0] is the same polynomial as [−1,0,1].
4. Nice to have: the edition lets the inputs in; what a right certificate is, and that each gets the yes.

**On the way**: Gauss's lemma or a direct argument for the step Q → Z; Eisenstein; shift by 1 keeps irreducibility; factors modulo p with full search for divisors up to half the degree; unique factorization modulo p, or that a divisor's degree is a sum of degrees of some of the given irreducible factors; 2, 3, 5, 7 prime.

**Where I'd look for holes**: *irreducible* true of everything because the product is emptied; equality of lists in place of polynomials; the theorem about another program than the file; "for any input" with a hidden premise.

## B. Edition 4: prime and Pell

**Definitions**: the same `PrimeNat` and "least solution", and the run of edition 4 (`LoomE4`), not that of edition 3. The two programs as terms, compared site by site with a file. *The base has no edition 4 form of program 08 or 10*, so the package has to bring the files, and must say where they come from.

**Theorems**
1. `primeRun` for edition 4: any schedule, input, allowance; yes gives question n c and `PrimeNat n`. Word for word that of edition 3 but for the name of the run and of the program.
2. `smallestRun` for Pell in the same way.
3. Accepting: right certificates get the yes at some price (`yes_iff_good`, `accepts`, `acceptsLeast`), or a clear word that it's left out.
4. Tool: value of a run in edition 4, covering the seven new operations; division by 0 must be treated as the edition does.
5. Controls: one yes and one no computed by the kernel, with prices equal to the evaluator's.

**Holes**: programs differing from the files; a run of edition 3 under the name of 4; a check that only compares a digest which it makes itself.

## C. The cost limit

**Definitions**: a size of the input a reader can compute by hand (digits of n, number of nodes or rows or cells of the certificate); a formula F(size) → allowance ⟨W, C⟩ in closed form, not "the cost of the run" under another name.

**Theorems**
1. `enough`: for every n and certificate c (right or wrong; best: every value at all) and every allowance k ≥ F(size), without a schedule: **there is** an outcome o with `Runs program none (question n c) k o`, and o is `returned a` for an answer a, or the failure that the program has for that input; never refused for want of allowance. Existence, not only "if it ends".
2. The answer is the right one: yes exactly for good certificates (from B), so that with F(size) a right certificate **does** get its yes.
3. The price paid is ≤ F(size).
4. Controls: a formula one too small somewhere must fail for a tight case, or at least a formula of 0 must not be provable; numbers on 7 and 1009.

**Holes**: "∀ o, Runs … → paid ≤ F" is true also when nothing runs; F may contain the price itself; size may be unbounded for the certificate; a premise such as `Good` that hides wrong certificates; the program not being B's program.
