"""The construction of THIBON.md section 3 (tent map), turned to a valley by reversal."""
from fractions import Fraction as F
from collections import Counter
def valley(part):
    pts=[]
    for k,M in Counter(part).items():
        x0,M=(F(0),M) if k==1 else (F(2,3),2*M) if k==2 else (F(2,2**k-1),M)
        y=x0
        while True:
            t=1-abs(1-2*y)
            pts+=[((y,j),(t,M-1-j if y>F(1,2) else j)) for j in range(M)]
            y=t
            if y==x0: break
    pts.sort(); rank={p:i for i,(p,_) in enumerate(pts)}; u=[rank[q] for _,q in pts]; n=len(u)
    return [n-1-u[n-1-i] for i in range(n)]
