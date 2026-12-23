"""Independent-from-Loom, ordinary E3 candidate evaluator with exact logical tariffs."""
from collections import Counter
from program import Case,N
import sys
sys.setrecursionlimit(30000)

def width(x):return max(1,x.bit_length())
def h(x):return width(x) if type(x)is int else 1
class Capped(Exception):pass
class Model:
    def __init__(self,doc,cap=4000000):
        self.doc=doc;self.defs=doc["program"]["definitions"];self.pool=doc["pool"]
        self.counts=Counter();self.prices={};self.activation_counts=Counter();self.cap=cap;self.events=0;self.W=self.C=0;self.spent_origins=set();self.contents={};self.first=None
    def getpool(self,l):
        if l not in self.contents:
            r=self.pool[l]
            if type(r)is int:x=r
            elif r[0]=="tuple":x=tuple(self.getpool(q) for q in r[1])
            else:x=Case(r[1],r[3],self.getpool(r[4]))
            self.contents[l]=x
        return self.contents[l]
    def pay(self,row,w,c):
        if self.events==self.cap:raise Capped(self.events)
        self.events+=1;self.W+=w;self.C+=c;self.counts[row]+=1
        p=self.prices.setdefault(row,[0,0]);p[0]+=w;p[1]+=c
        if self.first is None:self.first=(w,c)
        return self.events
    def run(self):
        f=self.doc["program"]["entry"];arg=self.getpool(self.doc["admissions"][self.doc["offered"][0]])
        self.pay("top.entry",1,0)
        x,_=self.invoke(f,[arg])
        assert self.events==sum(self.counts.values())
        return x
    def invoke(self,name,values):
        self.activation_counts[name]+=1
        f=self.defs[name]
        if "root" in f:
            env={name+"."+p:x for p,x in zip(f["parameters"],values)}
            return self.eval(name,f["root"],env)
        for r,rule in enumerate(f["rules"]):
            m={}
            def pat(p,x):
                if p[0]=="var":m[name+".r"+str(r)+"."+p[1]]=x;return True
                return isinstance(x,Case) and (x.name,x.tag)==(p[1],p[2]) and ((not p[3] and x.payload==()) or (len(p[3])==1 and pat(p[3][0],x.payload)))
            if all(pat(p,x) for p,x in zip(rule["patterns"],values)):return self.eval(name,rule["body"],m)
        raise AssertionError("unmatched")
    def eval(self,f,s,env):
        z=self.defs[f]["sites"][s];t=z[0]
        ev=lambda s:self.eval(f,s,env)
        if t=="local":return env[z[1]],self.pay("local.read",1,0)
        if t=="literal":return self.getpool(z[1]),self.pay("literal.read",1,0)
        if t=="call":
            args=[ev(a) for a in z[2]];origins=[a[1] for a in args]
            assert len(set(origins))==len(origins) and not self.spent_origins.intersection(origins)
            self.spent_origins.update(origins)
            orig=self.pay("call.ordinary",1,0)
            x,_=self.invoke(z[1],[a[0] for a in args])
            return x,orig
        if t=="let":
            x,_=ev(z[1]);return self.eval(f,z[2],dict(env,**{f+"."+s:x}))
        if t=="case_of":
            x,origin=ev(z[1])
            if not isinstance(x,Case) or x.name!=z[2]:return N,origin
            for j,(tag,body) in enumerate(z[3]):
                if x.tag==tag:return self.eval(f,body,dict(env,**{f+"."+s+".b"+str(j):x.payload}))
            assert z[4] is not None
            return ev(z[4])
        if t=="tuple":
            a=tuple(ev(k)[0] for k in z[1]);j=len(a)
            return a,self.pay("tuple.form",sum(h(x) for x in a)+j+1,j+1)
        if t=="case":
            x,_=ev(z[3])
            return Case(z[1],z[2],x),self.pay("case.form",h(x)+2,2)
        if t=="length":
            x,_=ev(z[1])
            if isinstance(x,tuple):
                j=len(x);return j,self.pay("length.tuple",1+width(j),width(j))
            return N,self.pay("length.wrong-kind",h(x)+1,0)
        if t=="get":
            x,_=ev(z[1]);i,_=ev(z[2])
            if isinstance(x,tuple) and type(i)is int:
                if i<len(x):return x[i],self.pay("get.inside",2+width(i),0)
                return N,self.pay("get.outside",h(x)+h(i)+1,0)
            return N,self.pay("get.wrong-kind",h(x)+h(i)+1,0)
        if t=="prim":
            op=z[1];x,_=ev(z[2][0]);y,_=ev(z[2][1])
            if type(x)is not int or type(y)is not int:return N,self.pay(op+".wrong-kind",h(x)+h(y)+1,0)
            a,b=width(x),width(y);m=max(a,b);p=width(2*(a+b+2))
            if op=="compare":
                xout=Case("order",0 if x<y else 1 if x==y else 2,())
                return xout,self.pay(op+(".same-width" if a==b else ".different-width"),a+b+4+4*p+(2*m if a==b else 0),2)
            if op=="add":
                r=x+y;return r,self.pay("add.natural",a+b+3*(m+1)+4*p,width(r))
            if op=="sub":
                r=max(x-y,0);return r,self.pay("sub.natural",a+b+a+4*p+2*(m+1),width(r))
        raise AssertionError(z)
    def metrics(self):
        return {"W":self.W,"C":self.C,"paid":self.events,"triples":self.activation_counts["middle"],
                "activations":dict(self.activation_counts),"rows":{k:{"count":v,"price":self.prices[k]} for k,v in self.counts.items()}}
