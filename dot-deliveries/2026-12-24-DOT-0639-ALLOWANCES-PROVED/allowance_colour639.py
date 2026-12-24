"""Narrow guarded candidate for example20; mathematical Evidence required.
Not an adopted allow.py registration. No evaluator, no writes."""
def bits(n):return max(1,n.bit_length())
def natural(x):return type(x) is int and x>=0
def pair(n,k):
    A=n*(n-1)//2;B=k*(k-1)//2;r=max(1,n);l=bits(max(5,n));p=bits(4*l+4);q=bits(4*r+4)
    counts=(115+105*n+42*k+66*A+33*B,5+5*n+k+5*A+3*B,4,31+21*n+9*k+9*A+5*B,n,4*n+2*k+2*A+B,2*n+3*A+B,n+3*A+B)
    quotes=((1,0),(2+l,0),(1+l,l),(4*l+4+4*p,2),(4*r+4+4*q,2),(5*l+4*p+2,l),(3*r+2*l+4*bits(2*(r+2)),r),(r+4+4*bits(2*(r+3)),1))
    return tuple(sum(c*v[i] for c,v in zip(counts,quotes)) for i in (0,1))
def grant_if_evidence(x):
    if type(x) not in (tuple,list) or len(x)!=5:return None
    n,k,rs,cs,qs=x
    if not natural(n) or not natural(k) or k>n:return None
    if not all(type(z) in (tuple,list) for z in (rs,cs,qs)):return None
    if len(rs)!=n or len(cs)!=n or len(qs)!=k:return None
    if not all(natural(z) for seq in (rs,cs,qs) for z in seq):return None
    if any(r.bit_length()>n for r in rs):return None
    if any(c>=k for c in cs) or any(q>=n for q in qs):return None
    def edge(i,j):return (rs[i]>>j)&1
    if any(edge(i,i) for i in range(n)):return None
    for i in range(n):
        for j in range(i):
            if edge(i,j)!=edge(j,i) or (edge(i,j) and cs[i]==cs[j]):return None
    for i,a in enumerate(qs):
        for b in qs[i+1:]:
            if a>=b or not edge(a,b):return None
    return pair(n,k)
