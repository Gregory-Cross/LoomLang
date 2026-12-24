# Before any report or proof

Written after reading the two programs only (`program.json` of 0595 at 8037d6d9, `measurement/fold-e4.json` of 0596 at 5a9c6724), with a printer of my own (`tools/pp.py`), before opening a report, a page, a proof, a log or an input of either author.

Words used here. A **definition** is a named function of the program; **none** is `option.0(⟨⟩)`, the value an operation gives on something that makes no sense; a **yes** is the answer the page will call "shown"; **reject** is every other answer.

## A, the shorter prime certificate (0595)

SOURCE, the program as printed:

```text
check(x)  = if len(x) = 4 and each x[i] is a number  then verify(x[0], x[1], x[2], x[3]) else 0
verify(n, k, e, a) = gate(n, k, e, a, 2^e)
gate(n, k, e, a, F) = if 0 < e, 0 < k, k odd, k < F, n = k·F + 1, 0 < a < n  then strong(n, a) else 0
strong(n, a) = [a^((n−1)/2) mod n = n − 1]       (1 or 0)
pow       = square and multiply from the low bit, every product reduced mod n by divmod
```

**What a yes must mean.** The answer 1 must mean: n is prime. The answer is a number (1 or 0), so "yes" is exactly the answer 1.

**Which inputs get a yes** (INFERENCE from the text): exactly the tuples ⟨n, k, e, a⟩ of four numbers with e ≥ 1, k odd, 1 ≤ k < 2^e, n = k·2^e + 1, 1 ≤ a ≤ n − 1 and a^((n−1)/2) ≡ −1 (mod n). Anything else, also a tuple that isn't four numbers, a non-tuple, or a field that is a tuple, gives 0 and never none (the `eq(x[i], x[i])` tests turn a non-number into 0 through `eqResult`).

**The mathematics, done here** (INFERENCE, my own proof). Let N = k·2^e + 1, e ≥ 1, and a^((N−1)/2) ≡ −1 (mod N). Let p be any prime factor of N, and d the order of a modulo p. Then d | N − 1 and d ∤ (N−1)/2 (else a^((N−1)/2) ≡ 1, and 1 ≢ −1 mod p because p is odd, since N is odd for e ≥ 1). Hence the 2-part of d is that of N − 1, which is at least 2^e; and d | p − 1, so p ≡ 1 (mod 2^e), p ≥ 2^e + 1. If N were composite it would have two prime factors, each ≥ 2^e + 1, so N ≥ (2^e + 1)². Therefore:

- **Enough:** N < (2^e + 1)², which is the same as **k ≤ 2^e + 1** (k·2^e + 1 < 2^(2e) + 2^(e+1) + 1 ⟺ k < 2^e + 2).
- **So k < 2^e is enough, with room**, and **k odd is not needed**: an even k only makes the 2-part of N − 1 larger, and the argument used "at least 2^e". e ≥ 1 is needed (for e = 0 the exponent (N − 1)/2 isn't the half of an even number in general, and N may be even). k ≥ 1 is needed only to exclude N = 1. 0 < a < N is not needed: only a mod N counts, and a ≡ 0 can't give −1; it is harmless.
- **What the program's conditions lose** (INFERENCE): an even k can always be rewritten with k odd and a larger e, and then k < 2^e still holds, so the odd-k rule loses no prime, but a user who writes k = 2 for 17 = 2·8 + 1 gets 0. The bound k < 2^e (instead of k ≤ 2^e + 1) loses the primes N = 4^e + 2^e + 1 with k = 2^e + 1, which have no other form: **7** (k = 3, e = 1, a = 3) and **73** (k = 9, e = 3) are such primes, and the program can show neither.
- **How sharp the bound is:** N < (2^e+1)² is what this proof gives; it is not the true edge. By brute force (`tools/proth_edge.py`), the least k, odd or not, for which some composite N = k·2^e + 1 has such a witness is 7 (e = 1, N = 15, a = 14), 21 (e = 2, N = 85), 87 (e = 3), 103 (e = 4), 585 (e = 5), 775 (e = 6), 1287 (e = 7). So any bound up to those would still be true, but none of them is as easy to state and prove as k ≤ 2^e + 1.
- **Completeness:** if N is prime, a is a witness exactly when a is a quadratic non-residue mod N (Euler's criterion), and half of 1..N−1 are. So every prime N = k·2^e + 1 with k odd, k < 2^e has a certificate, and the finder needs only try small a (for N ≡ 1 mod 8 and so on there is no closed form; trial of a = 3, 5, 7, … is enough in practice).

**The theorem I'd ask for.**
1. *Soundness:* if `check(x)` answers 1, then x = ⟨n, k, e, a⟩ of numbers and n is prime (stated with Mathlib's `Nat.Prime`, not with a definition of the authors).
2. *Exact meaning:* `check(x)` = 1 ⟺ the list of conditions above holds, and otherwise `check(x)` = 0; never none, never another value.
3. *Completeness:* for each prime n = k·2^e + 1 with k odd and 1 ≤ k < 2^e there is a, 0 < a < n, with `check(⟨n, k, e, a⟩)` = 1.
4. *Price:* the work and construction of the run as a function of the input that one can compute, with a theorem that the run with that allowance doesn't stop for want of it.

Things to check in the statements: that "prime" is Mathlib's; that the price theorem isn't true of every allowance or of none; that the 1 of the meaning is the program's own answer and not a value the proof makes.

## B, binary equations (0596)

SOURCE, the program as printed:

```text
main(p)  = p = ⟨n, G, kind, w⟩, m = len(G)
           every G[i] < 2^(n+1)                   (row: bits 0..n−1 the left side, bit n the right side)
           kind = 0:  w < 2^n,  sat(…)            w is an assignment, bit j the value of x_j
           kind = 1:  w < 2^m,  unsat(…)          w chooses rows, bit i for row i
           else false
sat:   for each row r: parity(r and w) = bit n of r          → linear.0 ("sat"), else false
unsat: a = xor of the chosen rows;  a = 2^n                  → linear.1 ("unsat"), else false
parity(n, s, v): while s < n: v := v xor (v >> s), s := 2s;  answer v and 1      (s starts at 1)
```

**What a yes must mean.** There are two:
- `linear.0(⟨⟩)` must mean: the system over GF(2) whose rows G names, in n unknowns, **has a solution**.
- `linear.1(⟨⟩)` must mean: it **has none**.

`truth.0(⟨⟩)` (false) and none are rejections and say nothing.

**Which inputs get a yes** (INFERENCE): `linear.0` exactly for ⟨n, G, 0, w⟩ with numbers n, w, a tuple G of numbers, every G[i] < 2^(n+1), w < 2^n, and for each row the parity of (G[i] and w) equal to bit n of G[i]. `linear.1` exactly for ⟨n, G, 1, w⟩ with the same form, w < 2^m, and the xor of the rows chosen by w equal to 2^n (the equation 0 = 1). The parity fold is right: after rounds with s = 1, 2, …, 2^(t−1), bit 0 holds the xor of bits 0..2^t − 1, and the loop stops at the first 2^t ≥ n; the bits at n and above are 0 because w < 2^n. n = 0 and m = 0 work (no equations: sat with w = 0; n = 0: a row 1 is the equation 0 = 1).

**A difference from A that the page must say** (INFERENCE): a malformed input does not always give false. `le(0, x)` on a non-number, `lt(G[i], …)` on a row that is a tuple, `len` of a G that isn't a tuple, or a `kind` that is a tuple gives none, and `case_of` on none gives none, so the answer is none. This is safe (none is no yes), but "otherwise false" would be wrong on the page and in the theorem.

**The two kinds of yes, mistaken for each other?**
- *By a reader:* yes, easily. In `truth`, case 0 is "no"; in `linear`, case 0 is "has a solution". A reader who has learnt "`.0` is no" from programs 08 to 13 reads `linear.0` the wrong way. Names on the page (and the answer written as `sat`/`unsat`) are needed.
- *By the theorem:* the danger is a statement "the answer is a yes → the system has a solution or has none", which is true of every system, or one that says only "sat ∨ unsat is decided". The theorem must tie `linear.0` to "∃ solution" and `linear.1` to "¬∃ solution", each by itself, with "solution" defined from G and n directly (bit j of G[i] times x_j, summed mod 2, equals bit n), not through the program's own `parityLoop`.

**The theorem I'd ask for.**
1. `main(p) = linear.0` → ∃ x : Fin n → ZMod 2 (or Bool) with every row's equation true.
2. `main(p) = linear.1` → no such x.
3. Exact meaning: each of the two ⟺ the list above; every other answer is false or none.
4. Completeness: for every solvable system an assignment w gets `linear.0`; for every unsolvable one some choice w of rows gets `linear.1` (the Fredholm alternative over GF(2)). Without 4, a program that always rejects would satisfy 1 to 3.
5. Allowance: a W and C as a formula in n, m and the size of the numbers, enough for every valid input of that shape.

## Questions I take to the comparison

- A: does the theorem use k odd and k < 2^e, or the weaker condition? Does it prove completeness?
- B: are the two kinds separate in the statement? Is "solution" defined independently of the program? Does the page say what none means? Is the allowance argued for every valid input or for the inputs that were run?
