# One certificate, from theorem to paid record

A polynomial can be nonnegative without being a sum of polynomial squares.
Consider Motzkin's M=x⁴y²+x²y⁴+1−3x²y².
The ordinary SOS obstruction is exact: a square factor can only have
monomials 1, xy, x²y, xy² (half the Newton triangle).
The coefficient of x²y² in a sum of such squares cannot be negative.
Here it is −3, so no polynomial SOS exists.

Yet Kaltofen, Li, Yang and Zhi (2012, §1.2, setting Z=1) give:
(1+x²)M = (1−x²y²)²+(xy−x³y)²+(x−xy²)².
https://kaltofen.math.ncsu.edu/bibliography/09/KLYZ09.pdf
The multiplier is at least 1 on R². Therefore the identity implies M≥0.

For Loom, encode the expanded left side as seven nonzero terms.
A term is a triple of natural exponents and a reduced rational coefficient.
For instance ((2,2,0), −3/1) uses numerator zrow.1(2), denominator 1.
Sort triples strictly; zero polynomial is the empty tuple.
The certificate lists three pairs, each with positive weight 1 and one square factor.

The checker validates shape and coefficient reduction.
It subtracts each weighted square from the left polynomial using exact
convolution and merge. Its residual must be literally the canonical zero.
No real-valued sampling, rounding, or certificate discovery is involved.

The exact start is EXAMPLE-motzkin-multiple.json.
Frozen model and actual Linux reference purchase agreed:
  result = 1, W spent = 44786, C spent = 3685, committed events = 9692.
  ordinary stdout bytes = 41585429.
  ordinary stdout SHA-256 = b07980d1ad1c8bb99926192cc7a5593d3c70b3b8cbe035be55c7f4315f881285.
  linked sample at entry: debit [1,0], immediately remaining [44785,3685].
  linked stdout SHA-256 = 2acf7dd50f5aae951165a600867369be80f8e03a7b1bf3a88fa055e0709c628a.
These are fields of the measured record ledger, not a fabricated full trace.
Old Linux reference wire; new draft byte equivalence not claimed.

Change just the constant of (1−x²y²) from 1 to 2.
The claimed sum changes by 3−2x²y², so the identity is false.
The same checker returns 0. A refusal is not proof of M's non-SOS status;
that requires the separate Newton triangle argument above.
Author evidence for separate integration review.
