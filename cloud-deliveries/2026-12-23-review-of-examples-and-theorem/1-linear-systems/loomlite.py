"""Reader 1's own evaluator of a resolved program graph (forms used by result 0317 only), with the E3-b prices.
Values: int = natural; tuple = tuple; Case(name, tag, payload)."""
import sys, json
from collections import namedtuple
sys.setrecursionlimit(20000)
Case=namedtuple("Case","name tag payload")
EMPTY=(); NONE=Case("option",0,EMPTY); TRUE=Case("truth",1,EMPTY); FALSE=Case("truth",0,EMPTY)
class Stop(Exception): pass      # grant exhausted (axis) or step cap
def bits(x): return max(1,x.bit_length())
def isnat(v): return type(v) is int
def istup(v): return type(v) is tuple      # Case is a subclass, so "is" matters
def h(v): return bits(v) if isnat(v) else 1

def decode(doc):
    pool=doc["pool"]; memo={}
    def d(k):
        if k in memo: return memo[k]
        x=pool[k]
        if isinstance(x,int): v=x
        elif x[0]=="tuple": v=tuple(d(y) for y in x[1])
        elif x[0]=="case": v=Case(x[1],x[3],d(x[4]))
        elif x[0]=="natural": v=int(x[2][::-1],2)
        else: raise ValueError(x)
        memo[k]=v; return v
    return d

class Machine:
    def __init__(self,program,constants,cap=200000):
        self.cap=cap; self.D={}
        for name,d in program["definitions"].items():
            self.D[name]=[tuple(name+"."+p for p in d["parameters"]),None]
        for name,d in program["definitions"].items():
            self.D[name][1]=self.comp(name,d["sites"],d["root"],constants)
        self.entry=program["entry"]
    def pay(self,w,c):
        self.n+=1
        if self.n>self.cap: raise Stop("cap")
        if self.W is not None:
            if self.w+w>self.W: raise Stop("work")
            if self.c+c>self.C: raise Stop("construction")
        self.w+=w; self.c+=c
    def comp(self,dn,sites,s,K):
        n=sites[s]; k=n[0]; go=lambda x:self.comp(dn,sites,x,K); pay=self.pay
        if k=="local":
            b=n[1]
            def f(e): v=e[b]; pay(1,0); return v
            return f
        if k=="literal":
            v=K(n[1])
            def f(e): pay(1,0); return v
            return f
        if k=="let":
            i,b=go(n[1]),go(n[2]); key=dn+"."+s
            def f(e):
                v=i(e); e=dict(e); e[key]=v; return b(e)
            return f
        if k=="call":
            args=[go(a) for a in n[2]]; D=self.D; t=n[1]
            def f(e):
                vs=[a(e) for a in args]; pay(1,0); ps,body=D[t]
                assert len(ps)==len(vs); return body(dict(zip(ps,vs)))
            return f
        if k=="tuple":
            args=[go(a) for a in n[1]]
            def f(e):
                vs=tuple(a(e) for a in args); pay(sum(map(h,vs))+len(vs)+1,len(vs)+1); return vs
            return f
        if k=="case":
            a=go(n[3]); nm,j=n[1],n[2]
            def f(e): v=a(e); pay(h(v)+2,2); return Case(nm,j,v)
            return f
        if k=="case_of":
            a=go(n[1]); nm=n[2]; arms={j:(dn+"."+s+".b"+str(i),go(b)) for i,(j,b) in enumerate(n[3])}; el=n[4] and go(n[4])
            def f(e):
                v=a(e)
                if type(v) is not Case or v.name!=nm: return NONE
                if v.tag in arms: key,b=arms[v.tag]; e=dict(e); e[key]=v.payload; return b(e)
                return el(e)
            return f
        if k=="length":
            a=go(n[1])
            def f(e):
                v=a(e)
                if not istup(v): pay(h(v)+1,0); return NONE
                j=len(v); pay(1+bits(j),bits(j)); return j
            return f
        if k=="get":
            a,b=go(n[1]),go(n[2])
            def f(e):
                t=a(e); i=b(e)
                if istup(t) and isnat(i) and i<len(t): pay(2+bits(i),0); return t[i]
                pay(h(t)+h(i)+1,0); return NONE
            return f
        if k=="prim":
            a,b=go(n[2][0]),go(n[2][1]); op=n[1]
            def f(e):
                x=a(e); y=b(e)
                if not(isnat(x) and isnat(y)): pay(h(x)+h(y)+1,0); return NONE
                p=bits(x); q=bits(y); m=max(p,q); P=bits(2*(p+q+2))
                if op=="add": r=x+y; pay(p+q+m+1+4*P+2*(m+1),bits(r)); return r
                if op=="sub": r=max(x-y,0); pay(p+q+p+4*P+2*(m+1),bits(r)); return r
                pay(p+q+3+4*P+1+(2*m if p==q else 0),2); return Case("order",0 if x<y else 1 if x==y else 2,EMPTY)
            return f
        raise ValueError(n)
    def run(self,v,W=None,C=None):
        self.W,self.C,self.w,self.c,self.n=W,C,0,0,0
        try:
            self.pay(1,0); ps,body=self.D[self.entry]; r=body({ps[0]:v})
            return r,self.w,self.c,self.n
        except Stop as e: return "stop:"+str(e),self.w,self.c,self.n-1

CONST={"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"true":TRUE,"false":FALSE,"none":NONE,
 "empty":EMPTY,"solution":Case("solution",0,EMPTY),"contradiction":Case("contradiction",0,EMPTY)}
def show(v): 
    if type(v) is Case: return f"{v.name}.{v.tag}({show(v.payload)})"
    if type(v) is tuple: return "⟨"+",".join(map(show,v))+"⟩"
    return str(v)
