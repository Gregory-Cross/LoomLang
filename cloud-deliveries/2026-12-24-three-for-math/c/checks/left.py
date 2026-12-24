"""left.py: what the short forms have over the bounds that come out of the parts (coef09.py, coef13.py), as polynomials for Lean; B = b+3, bits(4B+4) = e+5, 2^m = m+1+r. Stops if a coefficient is below 0."""
from sympy import symbols, expand, Poly
m,n,p,b,e,r=symbols('m n p b e r'); B=b+3; q=e+5
def u(t): return t[0]*B+t[1]*q+t[2]
def show(name,x,vs):
    P=Poly(expand(x),*vs); assert all(c>=0 for c in P.coeffs()),(name,P); print(name,':',str(P.as_expr()))
k=9*m+3*n+2*p+10; oW=k*(25*B+18*q+55); oC=k*(2*B+6)
F=dict(finite=([(230,160,581),(66,52,163),(218,148,443),(50,32,102)],[(18,0,66),(4,0,20),(18,0,42),(4,0,8)]),
 noPath=([(100,76,308),(15,12,32),(100,72,257),(0,0,0)],[(6,0,34),(1,0,4),(6,0,28),(0,0,0)]),
 negative=([(173,120,547),(0,0,0),(63,48,190),(50,32,102)],[(12,0,68),(0,0,0),(3,0,22),(4,0,8)]))
for name,(W,C) in F.items():
    for ax,o,T in(('W',oW,W),('C',oC,C)): show(name+' '+ax,o-(u(T[0])+n*u(T[1])+m*u(T[2])+p*u(T[3])),(b,e,m,n,p))
t=m+1+r; k=(n+2)*(t+2*m+4)
W=[(25,20,62),(37,32,105),(34,28,89),(77,64,172),(41,36,80),(158,128,499)]; C=[(2,0,6),(3,0,12),(2,0,10),(9,0,18),(4,0,10),(17,0,58)]
for ax,o,T in(('W',k*(25*B+20*q+62),W),('C',k*(2*B+7),C)): show('13 '+ax,o-sum(u(x)*y for x,y in zip(T,(n*t,t,n*m,m,n,1))),(b,e,m,n,r))
