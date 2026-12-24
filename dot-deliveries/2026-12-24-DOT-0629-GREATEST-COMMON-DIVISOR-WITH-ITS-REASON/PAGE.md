# Is that the greatest common divisor?
 
Offer the two natural numbers a,b, a proposed answer g, and three naturals s,u,v. If g>0, first check that dividing a and b by g leaves no remainder. Then check:
 
- **s=0:** a·u = b·v + g.
- **s=1:** b·v = a·u + g.
 
Any other s fails. Every common divisor divides both products, hence their difference g; and g itself divides both inputs. For g=0 the answer is yes exactly when a=b=0; evidence is then ignored. For exactly one zero the answer is the other input (use coefficient 1 on that input and 0 on the other).
 
**Lowest terms.** Feed a numerator and its positive denominator to that same check with g=1. For 14/25 take (0,9,5): 126 = 125+1. A zero denominator is not a fraction.
 
**Inverse.** For modulus m≥2 and candidate x<m, use the first equality with (a,b,g,s,u,v)=(a,m,1,0,x,q). A witness q is just the quotient of a·x by m. For 35 modulo 12 take x=11,q=32: 385 = 384+1. This certifies the least nonnegative residue; modulus 0 or 1 is outside this check.
 
A wrong witness can cause “no” even when the proposed g is right. A paid stop isn't “no.”
