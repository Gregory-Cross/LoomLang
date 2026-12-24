# How much allowance?
Pick an input and use both numbers. An exact logical grant pays exactly through the returned result, or through program 07's legitimate unmatched ending. A sufficient bound may leave much unspent. It assumes the exact graph and edition named below, admitted finite content and no external interruption. It cannot make a browser, disk, or process run all night safely. An unfinished run tells you no mathematical answer.

Let b(x)=max(1,binary digits of x), p(a,b)=b(2(a+b+2)), m=max(a,b). For natural x,y, a=b(x), b=b(y), the exact quote pairs are:
- add A(x,y)=(a+b+3(m+1)+4p,b(x+y))
- subtract S(x,y)=(2a+b+2(m+1)+4p,b(max(x-y,0)))
- compare Q(x,y)=(a+b+4+4p+(2m when a=b, else 0),2).
Add pairs coordinatewise. A wrong kind for any of these three quotes has W=h(x)+h(y)+1, C=0; h(n)=b(n), h(tuple/case)=1.

For standard shelf inputs:
1. **01** natural n: (3,0)+A(n,2). Example n=3: (32,3).
2. **02** natural n: (4,0)+Q(n,6).
3. **03** natural n: start with (6,0)+Q(0,0); for i=1..n add (6,0)+Q(i,0)+S(i,1)+A(i,i(i−1)/2). This is exact, not a logarithmic-time calculation for enormous n.
4. **04** tuple of naturals length j: let L=(1+b(j),b(j)); T(i)=(2,0)+L+Q(i,j). Start with (5,0)+T(j); for each i from j−1 down to 0 add T(i)+(6+2+b(i),0)+A(i,1)+A(field i,sum of fields after i). Counts repeated fields. Empty tuple costs (33,3).
5. **05** any admitted value: (4,0).
6. **06**, natural pair [n,q]: (15,0)+A(q,q)+Q(2q,n).
7. **07**, natural pair [m,n]: (16,0)+Q(m,n), plus (1,0) if equal or (2,0)+S(m,n) if m>n. If m<n the unmatched failure is part of the logical behavior.

01–05 have exact kernel-level formulas for E3 and E4; 06–07 E4 only in bound proof. For full malformed-content handling see the script; it is not an admission checker. Do not edit a proof's graph and keep using its grant.

08 uses a separate sufficient (not exact) formula, only on the exact joined E4 prime graph. Count D as max(3,width of every natural and tuple length in adapted input), L,I,R the leaf/internal/row occurrences; see PRIME.md. Never substitute this for legacy E3 program 08. The joined table has additional 1W in the root.

Use `python3 grant.py 1 input.json --edition E4 > my-input.json` on a distinct output file; then the ordinary shelf runner on matching program bytes and edition. Calculator doesn't find or approve a certificate. It refuses unknown graph/edition numbers; a missing formula is not permission to guess.
