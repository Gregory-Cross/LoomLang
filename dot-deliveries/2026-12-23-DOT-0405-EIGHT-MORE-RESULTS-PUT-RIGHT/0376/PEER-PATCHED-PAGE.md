# How can you prove an expression is never negative?

Take two real numbers x,y. You probably know `x²+y²≥2xy`.
Subtract the right side: `x²−2xy+y²=(x−y)²`, which is always ≥0.
At x=y it is zero. So it is nonnegative everywhere, but not strictly positive except at zero.
That difference matters.

A matrix is just a tidy way to organize coefficients. Put x² and y² coefficients on the diagonal,
and half the xy coefficient at each of the two matching off-diagonal positions:

```
[ 1  -1 ]
[-1   1 ]
```

The checker is given this matrix, fractions describing a lower triangle (diagonal ones),
and weights for squares. The fractions are stored with positive common denominators.
Here the triangle is `[[1,0],[-1,1]]` and weights `[1,0]`.
The product gives exactly the matrix above. The sum of weighted squares is `(x−y)²+0·y²`.
The point (1,1) is a nonzero vector giving zero; multiply the matrix by it and obtain (0,0).
That proves the nonnegative-but-not-strict answer, not merely a few tested examples.

If all weights are positive and the triangle has ones on its diagonal, the change of coordinates
is reversible: a nonzero vector cannot become the all-zero vector. At least one square is positive,
so the form is strictly positive away from zero. Example `x²+xy+y²`, multiplied by 2,
is `2(x+y/2)²+(3/2)y²`. The exact integer matrix is `[[2,1],[1,2]]`.
The checker verifies the literal product and positive weights, not approximate square roots.

## A nasty trap for testing

Try `q=(7x−y)²−x²`. Test every nonzero integer (x,y) with both coordinates from −5 to 5.
Every test is positive! If x≠0, `|7x−y|≥2|x|`; if x=0 then q=y².
But at (1,7), q=−1. So this form is not always nonnegative.
The exact checker accepts a negative point as decisive evidence, unlike a finite sample of lucky points.
If you make the test box bigger, choosing a bigger 7 gives the same kind of false confidence.

The checker has three explicit answers:
- `form.0`: strictly positive at every nonzero point (also nonnegative at zero).
- `form.1`: nonnegative everywhere and a nonzero null vector proves equality possible.
- `form.2`: not nonnegative everywhere; a verified point is negative.
Any other result, such as `0` or `option.0(⟨⟩)`, is a refusal and says nothing about the form.
The checker judges the matrix you give it. That the matrix belongs to your inequality is your own step.
A zero vector is never a negative witness or a nonzero equality witness. A failed certificate or
resource cap proves none of these. No unknown mathematical class: a rational decomposition
or rational negative witness always exists, but finite execution may not finish.

Three school inequalities: difference of squares `x²+y²−2xy`, Cauchy `3(x²+y²+z²)≥(x+y+z)²`,
and strict `x²+xy+y²>0` away from zero. See INEQUALITIES.md for the actual rational triangles.
The independent reader checked the first by hand, accepted its nonnegative certificate on Linux,
then tried false positivity with altered weights and zero/negative-point claims; checker refused.
Reader exact starts/results in reader/, replay commands in REPLAY.md.
The main form examples include the classical A,D,E root system matrices. Their model and physical
prices are listed in REPORT.md; a capped raw stream is incomplete, not a successful native check.

SOURCE: Hank Yang, *Semidefinite Optimization and Relaxation*, chapter2 Proposition2.1,
https://hankyang.seas.harvard.edu/Semidefinite/sdp.html (read 2026-12-23).
INFERENCE: the square, equality condition, exact negative witness and integer-box trap above.
PROPOSED: the finite E3 rational certificate; no new mathematical theorem or numerical solver claim.
