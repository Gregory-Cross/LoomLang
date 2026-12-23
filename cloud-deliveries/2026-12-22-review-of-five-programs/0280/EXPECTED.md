# 0280: expected, written before REPORT.md was opened

1. Claim. For naturals a, b: a tuple (d, p, q, x, y) with d, p, q natural, x, y integers is TRUE when a = d p, b = d q, a x + b y = d.
2. A true certificate has d = gcd(a,b). Proof: d divides a and b by the first two equations. Any common divisor c of a and b
   divides a x + b y = d. So d is the greatest one (in the order of divisibility).
3. Zero cases. (0,0): d = 0*x + 0*y = 0 is forced; p, q, x, y are free. So (0,0) has infinitely many true certificates.
   (a,0), a > 0: d = a, p = 1, q = 0, x = 1, y free. (0,b): mirror. For (a,b) not (0,0), d > 0 and p, q are fixed.
   d = 0 with (a,b) not (0,0) is always false, since d p = 0.
4. What would prove the producer. State (u, v, A, B, C, D) with u = A a + B b, v = C a + D b, det = +-1. The inverse matrix has entries
   of the same absolute values, so a and b are combinations of (u, v) with coefficients |D|,|B| and |C|,|A|. At the end one of u, v is 0
   and the other is d; the quotients are then the absolute values of the coefficients of the zero row, SWAPPED: a = d |coefficient of b|.
   Signs: each row keeps a fixed sign pattern (+,-) or (-,+).
5. Bounds: |x| <= b/d and |y| <= a/d when both a, b > 0 (Cramer with det 1). With (a,0): x = 1 > 0 = b/d, so the bound fails there and
   must be excluded or replaced by max(1, .).
6. Subtractions M = sum of the continued-fraction quotients of a/b for a, b > 0, if the loop ends when one side is 0; one less when it
   ends at equality. Consecutive Fibonacci (F(k+1),F(k)), k >= 2: quotients 1,...,1,2 (k-1 of them), sum k; ends at equality: k-1.
7. Checker without multiplication: repeated addition; each of the four products costs the smaller factor in rounds, when it picks it.
   Bad certificates may have huge fields; then min(a,|x|) <= a still bounds the time. That bound min(d,p)+min(d,q)+min(a,|x|)+min(b,|y|)
   can be about 2 sqrt(a) at least in the first terms for a true certificate, d p = a.
8. Costs: subtraction one line in length L each, T of them: O((T+1)L). T can be as large as max(a,b) = 2^L: exponential in L.
   With division: O(L) steps, each O(L^2) at most: O(L^3) by the crude count, O(L^2) by the telescoping sum of len(q)*len(v).
9. A program must show: accepts true, refuses every false one with small fields; negative zero is not an object of its own;
   wrong kinds are refused and give no stuck state. 3,721 = 61^2 pairs.
