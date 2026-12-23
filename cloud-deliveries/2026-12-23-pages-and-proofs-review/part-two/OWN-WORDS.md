# The two theorems in the reviewer's own words

Written from PAGE.md alone, before any Lean file, STATEMENTS.md, REPORT.md or earlier review was opened.
Clock: 2026-12-23T11:01:32Z. PAGE.md sha256: 21bbc184ce6df19a7df555e28b49e69680e1f2af1c085969972e8d04d35e48d9

## Common form, "P returns v on x at the price p"
For every pair k = (W, C) of naturals (the grant, kinds: work, construction) the run of P's main definition on the one argument x with grant k has one outcome and no other:
- if p.W ≤ W and p.C ≤ C: answer v, paid exactly p, left (W − p.W, C − p.C);
- otherwise: no answer; the run is cut; it names a kind K with k.K < p.K. (Which kind, when both are short, the page does not say. What was paid until then it does not say either.)

Existence and uniqueness are both claimed. So termination is claimed for every grant, with the same v and p for all grants.

## Theorem 1, remainder by two
Let parity be the one-definition program: if n < 1 then 0, if n = 1 then 1, else parity(n − 2).
Hypotheses: n is a natural number, any size; nothing on the grant. Nothing else is named.
Claim: parity returns n mod 2 on n at the price F(n), where m = ⌊n/2⌋, bits(0) = 1, and
- F(n).W = 28 + Σ_{j=1..m} (5a_j + 14 + 4 bits(2a_j + 6) + 4 bits(2a_j + 8)), a_j = bits(j) + 1;
- F(n).C = 2 for n ≤ 1, and m bits(m) + 3m + 3 − 2^bits(m) for n ≥ 2.
Second claim: on every value that is not a natural (tuple, marked value) parity returns `none` at the price (6, 0).

## Theorem 2, sum of a tuple
Let sum(t) = go(t, 0, 0), go(t, i, s) = if i < length(t) then go(t, i + 1, s + t[i]) else s.
Hypotheses: t is a tuple of any finite length m ≥ 0, all fields naturals of any size; nothing on the grant.
Claim: there is a price G(t), given by a recursion along the fields, such that sum returns S = Σ t[i] on t at the price G(t). With L = bits(m), B = bits(S):
- G(t).W ≤ m(23 + 10L + 5B + 4(bits(4L+4) + bits(2L+6) + bits(4B+4))) + 13 + 5L + 4 bits(4L+4);
- G(t).C ≤ m(2L + B + 2) + L + 2.
Second claim: t is a tuple with some field not a natural: the answer is `none` (the price is not given on the page; I expect the theorem to give one or to say that there is one).
Third claim: the argument is no tuple: `none` at the price (11 + h, 0), h = bits(n) for a natural n and 1 for a marked value.

## What I expect to look for in Lean, since the page does not say it or says it loosely
1. That the grant is the whole budget of the run, and that an entry price (loading, reading the argument) is either in p or named as outside it.
2. That no-interruption is a hypothesis (the page: "Nothing about runs that the machine interrupts from outside").
3. That names, ids, order of definitions or choices left to the evaluator are not hidden hypotheses.
4. That "marked value" with contents (a marked value holding a number) is covered by h = 1.
5. That the exact price G is a formula and not only "some price"; that the bound holds also for m = 0 and S = 0.
