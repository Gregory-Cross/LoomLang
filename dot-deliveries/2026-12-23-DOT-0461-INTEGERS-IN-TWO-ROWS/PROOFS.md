# Proofs (INFERENCE, on paper)
Let D(P(a))=a and D(N(a))=−a−1. Distinct rows occupy disjoint subsets, and both mappings on naturals are injective. Every z>=0 has preimage P(z); every z<0 has preimage N(−z−1). Therefore exactly one encoding. Sign/magnitude needs separate zero invariant; no N zero in this choice.

Abs and K: D(N(a))<0, its magnitude is a+1 and always positive. D(K(m))=−m by separately checking m=0 and m>0; no truncation except safe decrement. Thus neg on both rows gives additive inverse. frompair: if a>=b then a−b>=0; otherwise b−a>=1, payload b−a−1 is nonnegative and decodes to a−b. Compare: positives compare payloads; negatives reverse order since −a−1 decreases strictly; every negative is less than every nonnegative. Equality iff rows and payloads equal.

Addition: P/P maps to a+b; mixed maps to a−b−1 or b−a−1 by frompair; N/N maps to −(a+b+1)−1=−a−b−2. Subtraction follows from additive inverse and addition. Multiplication: magnitude product and parity of signs suffice, K(0) removes any negative-zero attempt. All decrements are known positive or guarded.

Division: d=0 returns exactly (P(0),n); no remainder interval is demanded for this totalisation. For d≠0, A=|n|, B=|d|>0, A=Bu+v, 0≤v<B. The four rows:
| n,d rows | v=0 | v>0 |
| P,P | q=P(u),r=P(0) | q=P(u),r=P(v) |
| P,N | q=K(u),r=P(0) | q=K(u),r=P(v) |
| N,P | q=K(u),r=P(0) | q=N(u),r=P(B−v) |
| N,N | q=P(u),r=P(0) | q=P(u+1),r=P(B−v) |
Positive n gives qd=Bu; negative n with zero remainder gives −Bu; negative nonexact gives −B(u+1)+B−v=−Bu−v. B−v strictly between 0 and B. Uniqueness: if two pairs satisfy n=qd+r=q'd+r', then |d| divides r'−r, whose magnitude is <|d|, hence zero; d≠0 gives q=q'. For negative exact numerator u>=1. The N/P nonexact direct formula N(u) saves the intermediate adjustment/decrement; the general executable proxy uses signed magnitude adjustment then conversion, not the optimized direct formula.

Gcd: division gives a=b*u+r so common divisors of (a,b) exactly common divisors of (b,r). For b>0, r<b so recursion terminates by decreasing nonnegative second argument. At b=0 greatest nonnegative common divisor is a (gcd(0,0)=0 by convention). If g>0, both magnitudes divisible by g; signed factors reconstruct x,y, and if a common positive divisor k>1 divided both factors then kg>g divides both originals, contradiction. Conversely if g>0, g*s=x,g*t=y and gcd(|s|,|t|)=1 then every common divisor divides g: Euclid's equation establishes existence of integers alpha,beta with alpha*s+beta*t=1 by backward substitution of successive divisions ending in 1, so their linear combination of x,y equals g. For g=0 use x=y=0 and factors both P(0); otherwise reject a zero claim. This proves all operations for arbitrary integer values in well-shaped domain; finite tests don't establish admission, exhaustion, or implementation.

# Independent reader (SOURCE: separate reader given frozen specification only)
Their negation: P0→P0, P(a+1)→N(a), N(a)→P(a+1). They defined K(0)=P0, K(u+1)=N(u) and obtained exactly the four rows above, including d=P0→(P0,n). They independently used −B(u+1)+B−v=−Bu−v and |r−r'|<|d| uniqueness. Comparison: identical outcomes; our proxy adjusts u then K while their direct negative nonexact N(u) avoids redundant operations. No new semantic assumption.
