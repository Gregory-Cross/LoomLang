# Prices (SOURCE tariff; INFERENCE model; PROPOSED implementation)
E3 EDITION.md E3-b: local and literal reads (1,0); ordinary call (1,0); case formation (h(payload)+2,2); tuple formation (sum h+arity+1,arity+1); choice analysis and let structural. h is natural width or 1 for case/tuple. True P/N constructors each cost bits(a)+2 work and 2 construction, on obtained a. Sign/size pair with bit sign and magnitude m costs bits(m)+4 work and 3 construction (sign width=1). Negative row uses bits(m−1), never larger than bits(m), strictly smaller for m=2^k, k>=1. Representing a negative as choice thus saves one construction header/slot cell plus one bit when that bit-width changes in an independently constructed payload (not necessarily newly formed when the payload is reused). Matching choice tags structural; payload accesses are ordinary local reads. Sign/size tuple must enforce (sign=0 or 1) and no negative zero, and reading each field by get costs 2+bits(index) in addition to argument reads.

Let A(a,b),S(a,b),M(a,b),D(a,b),J(a,b) denote pair tariffs for natural add, truncated subtraction, multiplication, quotient/remainder and compare respectively. E3-b: a=bits(x),b=bits(y),m=max(a,b),p=bits(2(a+b+2)):
- A=(a+b+3(m+1)+4p, bits(x+y))
- S=(a+b+a+4p+2(m+1), bits(max(x−y,0)))
- J=(a+b+3+4p+1+2m*[a=b],2)
0430 corrected proposal: M=(a+b+(a+b)+8p+2(ab+a+b), bits(xy)). Division formula D: when y=0, (a+b+4,3); when y>0,a<b, (a+b+3(a+4)+8p,a+4); else B=b+1,K=a−b+1,N=6KB+2K+4B+1, (2(a+b)+5+8p+N,3+bits(q)+bits(r)).
These are tariffs of the named proposal, not physical cycles. For any reached expression the full exact price formula is sum of the rows of its reached operations plus paid reads/calls/formations; no charge from untaken branches.

Choice-operation arithmetic price beyond selections/read/call and constructor formation:
- compare: zero natural comparison for unlike rows, one J for like rows; sign-size likewise by tag before comparing magnitudes, reversing on negatives.
- negate: P(0) no arithmetic; P(a>0) safe S(a,1); N(a) A(a,1). Sign-size just flips tag with zero guard, no arithmetic.
- abs: P payload reuse; N A(a,1). Sign-size always reuses magnitude.
- add: P/P one A, N/N two A including increment; mixed one A then J and one/two S depending on branch. Sign-size same sign one A; differing signs J and one S (no offset).
- subtract: sum negate and add paths.
- multiply: two abs conversions as needed plus M, then J(z,0) and S(z,1) for nonzero negative result. Sign-size one M, zero guard and sign choice.
- qr: zero divisor test/return (original numerator retained, no natural D). Nonzero divisor: conversions as needed, one D on magnitudes, zero-remainder test for negative numerator; positive-positive no arithmetic beyond D; positive-negative K(u) has guarded decrement; negative-positive exact K(u) also guarded decrement, nonexact direct N(u) plus S(B,v); negative-negative exact no further arithmetic, nonexact A(u,1) and S(B,v). Sign-size uses same D and Euclidean correction but no conversions/decrement. Two constructor formations and one pair formation, except zero can hand on numerator. Our tuple proxy uses an extra general sign-adjustment path for N/P nonexact; direct N(u) shorter.
- gcd/factors: two abs conversions, sum D across Euclid's strictly decreasing remainders (plus comparisons), and two D with g positive to obtain signed factors; zero gcd branch skips these. Sign-size avoids conversions and decrement; arithmetic recurrence same.
- frompair: J, one S and possibly extra decrement S; sign-size no offset. (Separate ninth utility.)

Each measured proxy entry is well-shaped and funded under 0435 Model. Both representations used identical tuple shape to isolate indexing offset rather than giving one arm the cheaper choice. Data comprise six pairs listed in FREEZE. Table aggregates W/C/E over exactly six rows per representation; exact *proxy* tariffs only:
| task | two-row payload W/C/E | sign-size W/C/E |
|---|---:|---:|
| compare | 596/30/171 | 596/30/171 |
| negate | 1609/197/175 | 764/46/147 |
| add | 1923/210/222 | 1484/130/219 |
| subtract | 2605/265/369 | 2141/180/360 |
| multiply | 11940/497/269 | 10288/197/213 |
| quotient/remainder | 4292/362/371 | 3246/201/319 |
| absolute | 578/82/72 | 72/0/48 |
| gcd/factors | 11852/785/558 | 10436/552/498 |
| frompair | 1059/107/96 | 1059/107/96 |

The 64-bit mixed pair dominates some totals. Natural zero comparisons, local copying, and sign xor in proxy aren't an optimized choice-head implementation. No exact whole-program price claim for actual named choice; its structural differences above are essential. No signed implementation time claim, no owner decision reversal.
