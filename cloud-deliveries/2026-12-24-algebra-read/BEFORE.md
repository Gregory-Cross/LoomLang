# Before opening the three deliveries

Written 2026-12-24T21:34:24Z, before any file of A, B or C was opened. PROPOSED, my own expectations. What I had seen by then: the first lines of the three commits (that of A speaks of "both sound for typed actual runs" and of "57/58 completed comparisons"), part of a list of file names, and the old reader of edition 4 with its loans from edition 3.

## A. Does a system of linear equations have a solution?

**The question.** A table A of m rows and n columns and a column b, entries fractions. Is there x with A·x = b, x in fractions?

**Evidence.** *Yes*: x itself. Multiply out, compare m rows. *No*: a multiplier y for each equation, with y·A = 0 in each column and y·b ≠ 0. Enough because a solution x would give 0 = (y·A)·x = y·(A·x) = y·b. That there is always one of the two (Fredholm's alternative) isn't needed for soundness, only for "a rejection could have been avoided".

**What a yes must not be taken for**

1. "Has a solution" isn't "has one solution", nor "has a solution in whole numbers", nor one in positive numbers.
2. "Has no solution" holds in every field that contains the fractions, so also for real and complex numbers. It does *not* hold modulo a prime.
3. A rejection says nothing: neither "no solution" nor "solution".
4. The yes is about the numbers in the file, not about the rounded numbers of somebody's measurement.

**Where I expect holes.** A denominator 0: if equality is by cross products, 0/0 equals everything. Rows of unequal length, cut to the shorter one. x or y too short or too long. No equations or no unknowns (0 = 0 has a solution, 0 = 1 has none). A sign with a "minus zero". y·b ≠ 0 tested on a not reduced fraction. The question returned must be the question asked, not one repaired by a helper.

## B. Can a polynomial be factored?

**The question.** f with fractions (or whole numbers) as coefficients, of degree at least 1. Is f = g·h with both degrees at least 1?

**Evidence.** *A factorisation*: g and h; multiply. Both degrees must be checked, after leading zeros are gone. *None*: (1) Eisenstein, also after a shift x → x + s; (2) factors modulo primes p that don't divide the leading coefficient, each checked for being irreducible modulo p, with the possible degrees of a proper factor compared over all the primes. Enough because a factorisation over the fractions gives one over the whole numbers with the same degrees (Gauss), and that gives one modulo p with the same degrees, since p doesn't divide either leading coefficient; then the degree of g is a sum of degrees of some of the listed factors, for each p.

**What a yes must not be taken for**

1. "Can't be factored" is over the fractions. x² + 1 and x² − 2 split over larger fields.
2. "A factorisation checked" doesn't say that the factors can't be split further.
3. **"Nothing shown" isn't "can be factored".** There are irreducible polynomials for which neither kind of evidence exists.
4. Constants (2x + 2 = 2·(x + 1)) aren't factors here, though they are over the whole numbers.

**Where I expect holes.** A leading coefficient 0; p that isn't prime (4, 1, 0); p dividing the leading coefficient, which lowers the degree; a "modulo p" factor whose irreducibility is believed and not checked; the empty product; degree 0 and the zero polynomial; a constant factor taken for a proper one; reduction of negative coefficients modulo p.

## C. The reader without `partial`

Every recursion needs a measure. My own choice for each, with the reason that its bound can't be reached:

| Function | Bound | Why it is enough |
|---|---|---|
| `readValue`, `readItems`, `readMembers` | the number of letters left | each call eats a letter |
| `build` | labels of the pool not yet on the path | a label on the path is refused as cyclic |
| `rootGrounds` | 100,001 less `walked` | the function counts itself |
| `reservedGrounds`, `closure` | labels not seen yet | each new label is entered before going below it |
| `expr` | sites not yet in `seen` | a second visit is refused |
| `pattern` | the size of the written pattern | it is a tree |

**What could change without a test noticing**

1. **Which error comes first.** In `expr`, "no site" comes before "reached twice", and both before anything about the node. If a used-up bound says something of its own, a document with two faults may get the other one. The sets compare mostly good documents.
2. **What a used-up bound says.** If it returns an empty list (`closure`, `reservedGrounds`) in place of an error, a too small bound gives a *shorter* list silently: a missing name in the catalogue, or a missing ground, so a refused document runs.
3. **The three counts at 100,000**: off by one, and only there. Also "each label counted once" in one walk and "with repetitions" in the other.
4. **The 64 open containers**: 64 allowed, 65 refused, also when mixed.
5. **`l == r` in an operation on two numbers**: the only place where one site may stand twice. A rewrite as two visits would refuse `x + x` written with one site; dropping the check would take a repeated site.
6. **Time**: a bound that is carried as a list, or a proof term that is computed; a pool of 10,000 entries; a definition of 10,000 sites. `seen.contains` is quadratic already.
7. **Depth of the stack** at a string of 10 MB or a chain of 100,000 `let`.
8. Text outside ASCII, a byte that isn't UTF-8, digits like "٣" (`isDigit` takes only 0 to 9), 01, an empty string as a name.

**What I would want proved**: old = new can't be stated about a `partial` function, since Lean knows nothing of it. So what can be proved is: the bound never runs out, that is, the new functions satisfy the *equations* of the old text. If only tests compare them, that must be said.

## What would make me say take, mend, leave

- **Take**: my own proof goes through for exactly the test that the program makes; no wrong evidence passes; Lean's theorem names the program of the shelf's file and every input, or says which inputs.
- **Mend**: the mathematics holds, and what is wrong is words, a shape check, or a missing link in the proof that I can close.
- **Leave**: a yes for a false claim that isn't mendable in the program's own form, or a program that no mathematician would open twice.
