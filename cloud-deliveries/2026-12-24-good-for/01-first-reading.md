# First reading, before any report

Written from the programs alone, printed by `tools/show.py`. No REPORT, README, HANDOFF, table or statement of the three deliveries was open. One slip: file names and the generators `make_program.py`, `programs.py`, `finder.py` were seen, since they hold the same text as the programs. INFERENCE throughout, unless a line says otherwise.

## A, the largest matching

Input ⟨left, right, edges, matching, left cover, right cover⟩. 16 definitions, 357 sites. Answer 1 or 0.

- **Yes (1)**: the edges run between a left side and a right side; the matching is a set of these edges, no two of which share an end; the cover has as many points as the matching has edges and touches every edge. So no matching has more edges: each edge of a matching needs a cover point of its own.
- **No (0)**: this certificate fails, or the input has another shape. The matching may still be the largest.
- **What a visitor would get wrong**
  1. That the program finds the matching. It checks one.
  2. That it works for any graph. It needs two sides. For a triangle no such certificate exists.
  3. That 0 means "there is a larger one".
  4. That this is what edition 4 is good for. **It isn't**: the only new operations are `and`, `or`, `xor`, used on single 0/1 answers. A choice does that in edition 3, and stops at the first failure. I expect the same program to be cheaper on edition 3. To be measured.

## B, a linear system over the field with two elements

Input ⟨n, rows, mode, w⟩. A row is one number: digit i is the coefficient of unknown i, digit n the right side. 8 definitions, 211 sites.

- **Yes**, two kinds. `linear.0(⟨⟩)` (mode 0): w, read as n bits, solves every equation. `linear.1(⟨⟩)` (mode 1): the rows that w marks add up to 0 = 1, so there is no solution.
- **No**, `truth.0(⟨⟩)`: this w shows nothing. The system may have a solution or none. `option.0(⟨⟩)`: a number was expected and something else stood there.
- **What a visitor would get wrong**
  1. `linear.0` looks like "no" and `linear.1` like "yes". It is the reverse of what one expects from "has a solution".
  2. **n is part of the question, and nothing guards it.** With n too large the digit for the right side is read as one more unknown. The answer is right, for another system. The version with tuples of bits can't be misled so: there each row has a length.
  3. That the program solves the system.
  4. The digits run from the low end, so a row written from left to right is the wrong way round.
- `le(0, x)` in `main` is never false: it is a test of the kind of x, and ends in `option.0`.
- The parity of n digits is taken digit by digit, with a shift of the whole number each time. That is about n² per row. Folding needs about log n steps.

## C, a prime of 100 digits

9 definitions, 601 sites. This is program 08 of the shelf with `mul`, `mmul` and `pow` replaced by three short definitions with `mul`, `divmod`, `shr` and `and`; `rows`, `prime` and `check` do the same work as before. `power_demo` is reached from nowhere.

- **Yes**, `prime.0(⟨⟩)`: n is prime. The certificate is a tree of g and all prime factors of n − 1, each with its own certificate. There is also `composite.0(⟨⟩)`, for two factors.
- **No**, `truth.0(⟨⟩)`: the certificate fails. n may be prime. `unknown.0(⟨⟩)` is an answer to the claim "I don't know" and says nothing.
- **What a visitor would get wrong**
  1. That any prime of 100 digits can be done. All prime factors of n − 1 are needed. **The five primes here are all k·2^e + 1 with k below 1000, picked because n − 1 falls apart at once.** For a prime picked at random that is a hard task, and nothing here does it.
  2. That `prime.0` is a "0", so a no.
  3. That Loom is fast at this. Any algebra system is faster. What one gets is the record.

## The rows of program 13

Input ⟨n, G, d⟩ without a certificate. **Yes**, `code.0(⟨⟩)`: d is the least distance. It goes through all 2^m sums of rows. Here a **no means something**: if the input has the right shape, d is wrong. It uses edition 4 as it is meant: `xor` adds two whole rows, and x `and` (x − 1) removes a one.

## Order before measuring

INFERENCE. B shows best why edition 4 exists, once parity is folded; C is the easiest to grasp and the largest step over edition 3; A is a good example of a certificate and shows nothing of edition 4.
