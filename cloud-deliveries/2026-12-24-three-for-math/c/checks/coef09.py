import sys; sys.path.insert(0,sys.argv[1]); import allow_walk650 as A
# linear in (1,B,q) for given counts: read coefficients by differencing with fake bits
def comp(route,**k):
    out=[]
    for ax in (0,1):
        f=lambda B,q:_g(route,B,q,**k)[ax]
        z=f(0,0); out.append((f(1,0)-z,f(0,1)-z,z))
    return out
def _g(route,B,q,n=0,m=0,p=0,pre=0,cyc=0,post=0):
    calls=[]
    def bits(x): calls.append(x); return B if len(calls)==1 else q
    A.bits=bits
    return A.grant(dict(route=route,n=n,m=m,p=p,M=0,pre=pre,cyc=cyc,post=post))
def sub(a,b): return [tuple(x-y for x,y in zip(u,v)) for u,v in zip(a,b)]
for r in('finite','noPath','negative'):
    z=comp(r); print(r,'const',z)
    for v in(('n','m','p') if r=='finite' else ('n','m') if r=='noPath' else ('pre','n','m')): print('  per',v,sub(comp(r,**{v:1}),z))
