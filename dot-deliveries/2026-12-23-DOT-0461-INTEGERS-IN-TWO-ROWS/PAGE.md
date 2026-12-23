# Integers in two rows — proposed library
An integer is either Nonnegative(a) or Negative(a), each a number.
Read Nonnegative(a) as a; read Negative(a) as −a−1.
Zero is Nonnegative(0), and Negative(0) is −1.
Never call the negative payload its magnitude.
Write P and N for the two names in derivations.
Absolute value returns a for P(a), a+1 for N(a).
K(0)=P(0); K(m)=N(m−1) for positive m.
Negate P(a) with K(a), negate N(a) with P(a+1).
Compare numbers within P in the usual direction.
Compare payloads within N in reverse direction.
Every N is less than every P.
To make a−b, return P(a−b) if a≥b, N(b−a−1) otherwise.
P(a)+P(b)=P(a+b); N(a)+N(b)=N(a+b+1).
P(a)+N(b) uses a−(b+1); swap operands for N+P.
Subtract by adding the negation.
Multiply magnitudes; choose K if rows differ, P otherwise.
Divide magnitudes once, A=Bu+v, 0≤v<B for B>0.
If numerator is negative and v>0, increase u and replace v by B−v.
Choose quotient K if signs differ, P otherwise; remainder P(v).
For divisor zero return (P(0), original numerator), even negative.
Use Euclid on magnitudes, then divide by gcd to get signed factors.
If both inputs are zero, gcd and both factors are zero.
For a gcd certificate verify both products and coprime factors.
Do not confuse exact returned values with a particular implementation's prices.
