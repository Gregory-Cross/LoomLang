# A small equation with a very large answer

Find positive whole numbers x,y such that x²−dy²=1, with d a nonsquare.
For d=2 the smallest answer is (3,2). For d=61 it is (1766319049,226153980).
Checking those numbers multiply out correctly is easy. Why can't smaller ones work?

Continued fractions answer the second question. The square root of 13 is
[3; overline(1,1,1,1,6)], a repeated block of length 5.
The first five successive approximations are 3/1,4/1,7/2,11/3,18/5.
Their squared differences x²−13y² are −4,3,−3,4,−1.
The odd period means 18+5√13 is the first negative-norm unit.
Square it: (18²+13·5²)+2·18·5√13 = 649+180√13.
That is the smallest positive solution; its square is another solution,
842401+233640√13, which must not pass a **smallest**-solution checker.

The general theorem is classical. If the least period L is even, the first
+1 solution is the convergent through a_(L−1), and −1 has no solution.
If L is odd, that convergent solves −1 and its square solves +1 minimally.
See [Mollin–Srinivasan, theorem 2.1](https://doi.org/10.4153/CMB-2011-118-9)
(2012, read 2026-12-23); PROOFS.md explains exactly what the program checks.

The evidence records integer triples (m,q,a) for successive complete quotients.
For 13 they are (3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6).
The checker verifies all the floors with integer inequalities and all recurrences
with integer equalities. It must discover the *first* period end, not just a repeat.
It then checks your x,y against the computed least solution, not merely its norm.
Thus no floating-point square root, division primitive or large solution search is
needed within the checker. Its natural multiplication is built from doubling.

The admitted input is the ordered tuple (d,x,y,mode,a0,period), with nested triples.
Mode 0 asks for the +1 fundamental pair; mode 1 for the −1 fundamental pair;
mode 2 asks for proof of no −1 solution, with x=y=0 sentinel.
Only pell.0(empty), pell.1(empty), pell.2(empty) respectively are certificates.
truth.0(empty) refuses the supplied claim, not the whole equation.
A work/construction stop is unknown; it proves nothing about solvability.
Square d, d=0, d=1 are outside this checker.

This small computation has an exact price. E3 counts work and construction
(two finite logical accounts, not elapsed time or RAM). For d=13 and mode0
the model needs W=23237, C=1968 across 3219 paid events.
The checker’s period and digit bound is explained in PRICE-PROOF.md.
TABLE-ACTUAL.csv shows all d from 1 through 200, including squares and −1 verdicts.
The maximum x there is 2469645423824185801 at d=181.
The finite data corroborate the old theorem; they do not replace the proof.
The table matches the 59 square-free rows below 100 read from CRC, §1.8.4.2.
The 60th square-free number, d=34 with (35,6), is not among those read.

Try it from this packet (Python 3, no third-party packages):
  python -B -c "from checker import *; from panel import make; m=Meter(compile_program()); print(show(m.run(make(13,0))),m.W,m.C,m.E)"
This is the transparent price model, not an installed evaluator.
To try exact E3 on Linux, use the hash-bound workshop evaluator and replay
instructions in REPLAY.md (also construct the standalone JSON with start()).
The independent reader's four actual d=13 checks include refusing the second unit.
The modern draft wire names are not certified by this earlier Linux reference build.
No Windows or other-machine execution was performed.
