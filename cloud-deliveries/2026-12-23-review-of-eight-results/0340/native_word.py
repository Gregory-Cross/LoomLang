import collections
def word(parts):
    """the short proof's block map, written from PAGE.md: sort points, map blocks, invert"""
    from fractions import Fraction as F
    m=collections.Counter(parts);bl_={}
    for k,c in m.items():
        if k==1: bl_[F(1)]=c
        elif k==2: bl_[F(1,3)]=2*c
        else:
            x=F(1,2**k-1)
            for _ in range(k): bl_[x]=c;x=abs(2*x-1)
    pos={};i=1
    for x in sorted(bl_): pos[x]=range(i,i+bl_[x]);i+=bl_[x]
    w=[0]*(i-1)
    for x in pos:
        t=pos[abs(2*x-1)]
        for a,b in zip(pos[x],t[::-1] if x<F(1,2) else t): w[b-1]=a
    return tuple(w)
