"""Specialized exact logical accounting under successful E3 semantics, not a Loom runner."""
from pathlib import Path
from itertools import product,permutations
from collections import Counter
from random import Random
import csv,json,math,time,hashlib,sys
P=Path(__file__).resolve().parent
def width(x): return max(1,x.bit_length())
def key(x): return x[0] if isinstance(x,tuple) else x
def h(x): return 1 if isinstance(x,tuple) else width(x)
def cmpw(a,b):
    a,b=width(key(a)),width(key(b)); m=max(a,b); p=width(2*(a+b+2))
    return a+b+4+4*p+2*m*(a==b)
class Meter:
    def __init__(self,pairs):
        self.W=self.C=self.E=self.compares=self.depth=0;self.pairs=pairs
    def pay(self,w,c,e,depth):
        self.W+=w;self.C+=c;self.E+=e;self.depth=max(self.depth,depth)
    def cmp(self,a,b,d):
        self.compares+=1
        self.pay(cmpw(a,b)+(10 if self.pairs else 2),2,7 if self.pairs else 3,d)
        return (key(a)>key(b))-(key(a)<key(b))
    def rev(self,items,d):
        for x in items: self.pay(h(x)+22,5,13,d)
        self.pay(2,0,2,d)
    def I(self,x,s,t,d):
        i=0
        while i<len(s):
            y=s[i]; here=d if t else d+i
            self.pay(11,0,7,here)
            c=self.cmp(x,y,here)
            if c<0 or (not t and c==0):
                self.pay(h(x)+(12 if t else 9),5,7 if t else 4,here)
                break
            self.pay(h(y)+(12 if t else 11),5,7 if t else 6,here)
            i+=1
        else:
            here=d if t else d+i
            self.pay(h(x)+(13 if t else 10),5,8 if t else 5,here)
        if t:self.rev(s[:i],d+1)
        return s[:i]+[x]+s[i:]
    def insertion(self,a,t,d):
        n=len(a);s=[]
        if t:
            for x in a:
                self.pay(18,0,14,d);s=self.I(x,s,True,d+1)
            self.pay(2,0,2,d)
        else:
            self.pay(2,0,2,d+n)
            for i in range(n-1,-1,-1):
                self.pay(16,0,12,d+i);s=self.I(a[i],s,False,d+i+1)
        return s
    def split(self,a,d):
        m=len(a)//2
        for x in a[:m]:self.pay(h(x)+35,5,22,d)
        self.pay(10+6*(len(a)%2),3,6+4*(len(a)%2),d)
        self.rev(a[:m],d+1)
        return a[:m],a[m:]
    def merge(self,a,b,t,d):
        i=j=0;r=[]
        while i<len(a) and j<len(b):
            here=d if t else d+len(r)
            self.pay(22,0,14,here)
            c=self.cmp(a[i],b[j],here)
            if c<=0:x=a[i];i+=1
            else:x=b[j];j+=1
            self.pay(h(x)+(12 if t else 11),5,7 if t else 6,here);r.append(x)
        right_empty=j==len(b) and i<len(a)
        self.pay((4 if t else 2)+right_empty,0,(4 if t else 2)+right_empty,d if t else d+len(r))
        if t:self.rev(r,d+1)
        return r+a[i:]+b[j:]
    def mergesort(self,a,t,d):
        n=len(a)
        if n<2:
            self.pay(2 if n==0 else 8,0,2 if n==0 else 6,d);return a
        self.pay(29 if t else 28,0,23 if t else 22,d)
        a,b=self.split(a,d+1)
        a=self.mergesort(a,t,d+1);b=self.mergesort(b,t,d+1)
        return self.merge(a,b,t,d+1)
    def run(self,x,arm):
        self.pay(4 if arm=="IT" else 3,0,4 if arm=="IT" else 3,1)
        return self.insertion(x,arm=="IT",2) if arm[0]=="I" else self.mergesort(x,arm=="MT",2)
    def result(self):return (self.W,self.C,self.E,self.compares,self.depth)
ARMS=("IR","IT","MR","MT")
def calc(x,arm,pairs=False):
    m=Meter(pairs);r=m.run(x,arm);return r,m.result()
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def formula(n,arm,B=14,pairs=False,largest=False):
    """Exact integer price for uniform-width keys and ordinary min/max arrangements.
    All expression costs are tied to the frozen definitions, not physical timing.
    D counts total simultaneously open calls including unary entry.
    No input list is created even for n=10000.
    """
    u=1 if pairs else B
    K=4*B+4+4*width(4*B+4)+(10 if pairs else 2)
    Qe=7 if pairs else 3
    if arm[0]=="I":
        t=arm=="IT"; scans=n*(n-1)//2 if largest else 0
        if t and not largest: # equal/ascending prefix-first would scan all, here descending distinct min stops first
            pass
        # maximal scans includes last scan reaching nil, no stop; min stops immediately except first insertion
        stops=0 if largest else max(0,n-1)
        bases=n-stops
        W=(4 if t else 3)+(18 if t else 16)*n+2
        C=E=0;E=(4 if t else 3)+(14 if t else 12)*n+2
        W+=bases*(u+(13 if t else 10))
        E+=bases*(8 if t else 5)
        W+=stops*(11+K+u+(12 if t else 9))
        E+=stops*(7+Qe+(7 if t else 4));C+=2*stops
        W+=scans*(11+K+u+(12 if t else 11))
        E+=scans*(7+Qe+(7 if t else 6));C+=2*scans
        C+=5*(n+scans)
        if t:W+=scans*(u+22)+2*n;E+=13*scans+2*n;C+=5*scans
        return W,C,E,stops+scans,(4 if n else 2) if t else n+2
    from functools import lru_cache
    t=arm=="MT"
    @lru_cache(None)
    def f(k):
        if k<2:return (2,0,2,0,1) if k==0 else (8,0,6,0,1)
        a=k//2;b=k-a;x=f(a);y=f(b)
        sW=a*(u+35)+10+6*(k%2)+a*(u+22)+2
        sC=10*a+3;sE=22*a+6+4*(k%2)+13*a+2
        q=k-1 if largest else a;r=int(largest)
        mW=q*(22+K+u+(12 if t else 11))+(4 if t else 2)+r
        mE=q*(14+Qe+(7 if t else 6))+(4 if t else 2)+r
        mC=7*q
        if t:mW+=q*(u+22)+2;mE+=13*q+2;mC+=5*q
        return ((29 if t else 28)+sW+x[0]+y[0]+mW,sC+x[1]+y[1]+mC,(23 if t else 22)+sE+x[2]+y[2]+mE,x[3]+y[3]+q,max(3,1+x[4],1+y[4],3 if t else q+2))
    w,c,e,co,d=f(n)
    return w+3,c,e+3,co,d+1
def key_panel():
    for n in range(7):
        for x in product(range(4),repeat=n):yield "exhaustive",list(x)
    rng=Random(277)
    for i in range(1000):
        n=rng.randrange(201);yield "random",[rng.randrange(32) for _ in range(n)]
def main():
    a=json.loads((P/"INPUT_BINDINGS.json").read_bytes())
    for r in a["files"]:
        p=P.parent/"inputs"/r["path"];assert hashlib.sha256(p.read_bytes()).hexdigest()==r["sha256"]
    agg={};cases=Counter();tot=Counter()
    for family,x in key_panel():
        cases[family]+=1
        for pairs in (False,True):
            z=list(zip(x,range(len(x)))) if pairs else x
            expected=sorted(z,key=key)
            for arm in ARMS:
                out,c=calc(z,arm,pairs);assert out==expected,(family,z,arm)
                assert Counter(out)==Counter(z)
                k=(family,"pair" if pairs else "natural",arm)
                t=agg.setdefault(k,[0]*6)
                for i in range(4):t[i]+=c[i]
                t[4]=max(t[4],c[4]);t[5]+=1
                tot["sorts"]+=1
    assert cases=={"exhaustive":5461,"random":1000} and tot["sorts"]==51688
    rows=[]
    for k,v in agg.items():rows.append(dict(family=k[0],representation=k[1],arm=k[2],W=v[0],C=v[1],E=v[2],compares=v[3],max_depth=v[4],runs=v[5]))
    (P/"PANEL.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("panel",dict(cases),dict(tot),flush=True)
    checks=0
    for n in range(7):
        items=list(range(8,8+n))
        for pairs in (False,True):
            for arm in ARMS:
                lo=[10**99]*4;hi=[-1]*4
                for xx in permutations(items):
                    x=list(zip(xx,range(n))) if pairs else list(xx)
                    _,c=calc(x,arm,pairs)
                    for i in range(4):lo[i]=min(lo[i],c[i]);hi[i]=max(hi[i],c[i])
                    checks+=1
                for extreme in (False,True):
                    f=formula(n,arm,4,pairs,extreme)
                    ref=(hi if extreme else lo)
                    assert tuple(f[:4])==tuple(ref),(n,pairs,arm,extreme,f,ref)
    print("uniform-width extrema permutation checks",checks,flush=True)
    ans=[]
    for n in (10,100,10000):
        for pairs in (False,True):
            for arm in ARMS:
                for hi in (False,True):
                    ans.append(dict(n=n,representation="pairs" if pairs else "naturals",arm=arm,extreme="max" if hi else "min",uniform_bits=14,price=dict(zip(("W","C","E","comparisons","depth"),formula(n,arm,14,pairs,hi)))))
    (P/"SYMBOLIC.json").write_text(json.dumps(ans,indent=2)+"\n")
    print("symbolic 10,100,10000 only",len(ans))
if __name__=="__main__":main()
