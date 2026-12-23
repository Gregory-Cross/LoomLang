# Readable notation of the actual candidate
**PROPOSED explanatory notation**, not implemented Loom surface syntax. The generated PROGRAM-FULL.json and PROGRAM-SCALAR.json are the actual written resolved form used in the starts. checker.py builds them from the same compact expression notation as bound 0270, replacing the two final tests. All arithmetic/comparison is natural, get is zero-based, "if" is analysis of truth.1 (otherwise no positive conclusion), and loops below expand to recursive calls with ordered paid arguments.

## Full checker, all 18 definitions
- natok(x): compare x with 0; true on equal or greater.
- positive(x): compare x with 0; true only on greater.
- eqn(x,y): compare x,y; true on equal.
- neqn(x,y): compare x,y; true on less or greater.
- signedok(x): match signed.0(a), require natok(a); signed.1(b), require positive(b).
- vecok(xs,n): require length(xs)=n; then vecScan(xs,n,0).
- vecScan(xs,n,i): if i=n true; if i<n require signedok(xs[i]), recur at i+1; if i>n false.
- rows(A,m,n,i): if i=m true; if i<m require vecok(A[i],n), recur at i+1; otherwise false.
- mul(a,b): choose larger factor and smaller counter; call mulLoop(larger,smaller,0).
- mulLoop(a,n,s): if n=0 return s; if n>0 recur (a,n−1,s+a); otherwise false.
- prod(x,y): match both signs; multiply magnitudes; same signs return (product,0), opposite signs return (0,product).
- dot(a,b,n,i,p,q): if i=n return (p,q); if i<n set (u,v)=prod(a[i],b[i]); recur (a,b,n,i+1,p+u,q+v). Otherwise false.
- dotcol(A,y,m,j,i,p,q): same as dot but use prod(A[i][j],y[i]), stop at i=m.
- sameDiff(r,s): eqn(r[0]+s[1],r[1]+s[0]).
- solveRows(A,b,x,d,m,n,i): if i=m true; if i<m require sameDiff(dot(A[i],x,n,0,0,0),prod(b[i],d)); recur at i+1; otherwise false. Here d is the positive signed case.
- zeros(A,y,m,n,j): if j=n true; if j<n compute r=dotcol(A,y,m,j,0,0,0), require eqn(r[0],r[1]), recur at j+1; otherwise false.
- witness(A,b,m,n,cert):
  - cert.0(sol): require len(sol)=2; d=sol[0], x=sol[1]; positive(d), vecok(x,n); require solveRows(A,b,x,signed.0(d),m,n,0); return literal solution.0(empty).
  - cert.1(y): require vecok(y,m), zeros(A,y,m,n,0); r=dot(y,b,m,0,0,0); require neqn(r[0],r[1]); return literal contradiction.0(empty).
- check(input): require length=5; take (m,n,A,b,cert) in written order; require natok(m),natok(n),length(A)=m,rows(A,m,n,0),vecok(b,m); return witness(A,b,m,n,cert).

## Restricted scalar, four definitions
Reuse natok, positive, eqn above. check:
1. Require len(input)=3, take (a,b,cert); compare a with 1, less/equal accepted (naturals only), greater rejected; require natok(b).
2. Match cert.0(x): require natok(x); if eqn(a,0) require eqn(b,0), else require eqn(x,b); return literal solution.0(empty).
3. Match cert.1(y): require eqn(y,1), eqn(a,0), positive(b); return literal contradiction.0(empty).
Only these branches produce conclusions. Any false guard/unsupported tag is refusal, not a conclusion. No search or certificate generation by the Loom program. Explicit listed witnesses are supplied as data in starts/; the Python generator has an independent simple arithmetic check, not a linear solver.
