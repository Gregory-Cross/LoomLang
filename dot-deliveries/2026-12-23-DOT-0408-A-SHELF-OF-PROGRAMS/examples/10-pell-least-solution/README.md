# Least Pell solution
pell.0(empty) proves the stated least positive integral solution x,y
of x²−d y²=1 (nonsquare integer d≥2). A rejection doesn't prove no solution.

The certificate gives a0=floor(sqrt(d)) and a full continued-fraction
period, rows (m,denominator,a) of the complete quotient recurrence.
It checks the period and the first norm-one convergent; odd period uses
the next repetition. This is a least-solution claim, not just substitution.

For d=2 the period has one row [1,1,2]. The first +1 solution is (3,2)
since 9−8=1 and y=1 gives no integer x. (17,12) also solves the equation:
289−288=1. It is not least, hence the second certificate is rejected.
Change x=3 to 4 in a copy, keeping y=2: 16−8≠1, reject if it completes.

Frozen examples (answer, paid [W,C]):
- [input-1.json](input-1.json): `{"result":"pell.0(⟨⟩)"}`, [5445, 433].
- [input-2.json](input-2.json): `{"result":"truth.0(⟨⟩)"}`, [5401, 429].

Run from root: `python -B examples/run.py 10-pell-least-solution --evaluator /path/to/evaluator`.
See [shelf](../README.md) for edited input, image SHA and limits.
