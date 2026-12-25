# Check an entire infinite sequence from a finite table

Start with two positive natural numbers a,b, index 0 and 1. Each later term is the sum of the preceding two. Supply a positive period M and rows (p,r,s): p is a proposed divisor, r the first index, s the repeat step.

A row has to pass all these checks:
1. 1<p<a,b, 0<s, 0≤r<s, and s divides M.
2. Start with (a mod p,b mod p), advance r times by (x,y)↦(y,(x+y) mod p). The first number must be zero.
3. Start instead with (0,1), advance s times by the same rule. The first number must be zero.
4. Across the entire table, each i=0,...,M−1 must have a row with i mod s=r.

No primality test is needed: any divisor strictly between 1 and the term rules out primality. The strict start inequalities make sure the term is not itself the divisor, even at the first two places. Linearity of the pair recurrence carries each verified zero along the step; coverage then proves every index is composite.

Use the attached reader table: one row has gone wrong. Work modulo its proposed divisor; do not calculate enormous terms. In this design yes says the displayed recurrence has no prime term, not that the starts are coprime. Coprimality of the example pair is a separate arithmetic fact. A no says this evidence fails, not that a prime term exists; running out of allowance says neither. This says nothing about finding a cover quickly.
