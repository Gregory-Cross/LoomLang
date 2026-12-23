# Polynomial irreducibility
answer.1(empty) or answer.2(empty) proves the supplied monic integer
polynomial is irreducible over the rationals by the stated method.
A rejected certificate need not mean it factors. No factor search here.

Coefficients are in increasing degree order. For [2,0,1], x²+2,
Eisenstein's test at prime 2 and shift 0 succeeds: all but the leading
coefficient are divisible by 2; the constant is not divisible by 4.

The corrected second polynomial is G=1−7x²+3x³+x⁴.
Modulo 2, (x+1)(x³+x+1) has irreducible degrees 1,3.
Modulo 3, (x²+1)² has degrees 2,2. A proper factor of a monic quartic can
be chosen of degree 1 or 2; no such degree is possible in both rows.
The program checks each factor and product, not just their degrees.
This is the genuine two-prime example; the earlier 1+5x²+3x³+x⁴
has a single-prime proof modulo 7, so is not the example claimed here.

Change constant 2 to 4 in the first input: Eisenstein at 2 fails
because 4 divides the constant. The polynomial need not factor.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"answer.1(⟨⟩)"}`, [2897, 234].
- [input-2.json](input-2.json): `{"result":"answer.2(⟨⟩)"}`, [54074, 4657].

Run from root: `python -B examples/run.py 12-irreducible-polynomial --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
