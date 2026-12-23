"""Exact component-wise finite recurrences for the candidate price model."""
from panel import *
from functools import lru_cache
def scale(p,i):return tuple(x*i for x in p)
def maxpairs(ps):return tuple(map(max,zip(*ps)))
# joint worst of alpha*lookup + beta*set, conditional on target presence e.
# delta is change in liveness of target under set; new value x is max width b.
@lru_cache(None)
def J(w,n,k,e,b,alpha,beta,delta):
    if not w:
        assert n==e
        L=(b+5,2) if e else (3,0)
        U=(b+6,2) if e+delta else (4,0)
        return plus(scale(L,alpha),scale(U,beta))
    H=1<<(w-1);i=int(k>=H);kk=k-i*H
    q=price("compare",k,H);s=price("sub",k,H) if i else (0,0)
    pL=plus(q,s,(21+i,0)) if n else (3,0)
    pU=plus(q,s,(16+i+2*(8 if n else 4),0))
    vals=[]
    for nt in range(max(e,n-H),min(H-1+e,n)+1):
        no=n-nt;new=nt+delta
        if no>H or no<0 or new<0 or new>H:continue
        left,right=(no,new) if i else (new,no)
        j=(4,0) if not left and not right else (13 if not left else 12,5)
        # Lookup stops at first empty subtree; set still descends.
        a=alpha if n else 0
        vals.append(plus(scale(pL,alpha),scale(plus(pU,j),beta),J(w-1,nt,kk,e,b,a,beta,delta)))
    assert vals
    return maxpairs(vals)

@lru_cache(None)
def W(w,n,base,b):
    if not n:return (3,0)
    if not w:return (13+bits(base)+b,6)
    H=1<<(w-1)
    return plus((32,0),price("add",base,H),maxpairs(
        plus(W(w-1,j,base,b),W(w-1,n-j,base+H,b))
        for j in range(max(0,n-H),min(H,n)+1)))
def exact(op,w,n,k,b,e):
    if op=="lookup":return J(w,n,k,e,b,1,0,0)
    if op=="remove":return plus((5,0),J(w,n,k,e,b,0,1,-e))
    if op in ("insert","change"):
        success=(e==0)==(op=="insert")
        return plus((b+10,2),J(w,n,k,e,b,1,1,1-e)) if success else plus((5,0),J(w,n,k,e,b,1,0,0))
    if op=="walk":return plus((5,0),W(w,n,0,b))
    assert op=="count"
    return plus((12,0),W(w,n,0,b),*(plus((10,0),price("add",i,1)) for i in range(n)))

def brute():
    w=2;b=8;obs={}
    for mask in range(16):
        t=EMPTY;n=mask.bit_count()
        for k in range(4):
            if mask>>k&1:t=set_(t,w,k,C("option",1,255))[0]
        for k in range(4):
            for op in ("lookup","remove","insert","change","walk","count"):
                e=mask>>k&1
                p=run(t,w,k,255,op)[1]
                key=(op,w,n,0,b,int(n>0)) if op in ("walk","count") else (op,w,n,k,b,e)
                obs[key]=maxpairs([p,obs.get(key,(0,0))])
    for k,v in obs.items():assert exact(*k)==v,(k,v,exact(*k))
    print("exact joint recurrence exhaustive width2:",len(obs),"conditional maxima match")

def main():
    brute()
    allmx={}
    for w in range(1,7):
        local={}
        for op in ("lookup","remove","insert","change","walk","count"):
            if op in ("walk","count"):
                vals=[exact(op,w,n,0,8,int(n>0)) for n in range((1<<w)+1)]
            else:
                vals=[exact(op,w,n,k,8,e) for n in range((1<<w)+1) for k in range(1<<w) for e in (0,1) if e<=n<= (1<<w)-1+e]
            m=maxpairs(vals);local[op]=m
            allmx[op]=maxpairs([m,allmx.get(op,(0,0))])
        print("width",w,json.dumps(local,sort_keys=True))
    print("joint exact component maxima over panel envelope",json.dumps(allmx,sort_keys=True))

    # large-n calculations are symbolic arithmetic only.
    for n in (100,10000,1000000):
        w=(n-1).bit_length();b=8
        q=lambda z:4*z+4+4*bits(4*z+4)
        s=lambda z:5*z+2+4*bits(4*z+4)
        l=b+5+sum(22+q(z)+s(z) for z in range(1,w+1))
        u=b+6+sum(46+q(z)+s(z) for z in range(1,w+1))
        treeH=2*bits(n)
        # explicit AVL/ordered-list schematic bounds: same nontrie Q max width w.
        a=22+q(w);rec=b+5
        # full replacement per ancestor, no rotations for change of existing value
        av=(treeH*a+rec,treeH*2+2,treeH*(a+2*w+2*b+50)+rec,treeH*10+2)
        ll=(n*a+rec,n*2+2,n*(a+w+b+20)+rec,n*8+2)
        # square capacity split 2^ceil(w/2) per row; explicit static get positions.
        r=1<<((w+1)//2);r2=(n+r-1)//r
        # Input two coordinates already paid by outer caller excluded equally.
        pw=lambda z:sum(2+bits(i)+2 for i in range(z)) # local+lit+get
        d=(2*(4+bits(r-1))+2,0,pw(r)+pw(r2)+r*(b+1)+1+r2*2+1+b+15,r+r2+4)
        sc=sum(max(1,z-1) for z in range(1,w+1))
        print("symbolic",n,"width",w,"trie lookup/change upper",(l,2*w+sc+2,l+u+b+10,9*w+2*sc+6),"AVL/list/tuple",av,ll,d)

if __name__=="__main__":main()
