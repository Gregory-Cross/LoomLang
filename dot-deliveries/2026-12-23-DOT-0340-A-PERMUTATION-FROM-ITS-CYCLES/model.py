"""Exact total resource estimate for the used E3 surface, independent of native trace emitter.
No backing/ownership/name or interruption semantics modeled. Wrong-kind/foreign analysis returns none.
"""
from dataclasses import dataclass
import sys
sys.setrecursionlimit(40000)
@dataclass(frozen=True,slots=True)
class Case:
    name:str
    tag:int
    payload:object
NONE=Case('option',0,());YES=Case('truth',1,());NO=Case('truth',0,())
def nat(x):return type(x) is int
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if nat(x) else 1
class PriceLimit(Exception):pass
class Machine:
    def __init__(self,doc,limit=None):
        self.defs=doc['program']['definitions'];self.entry=doc['program']['entry'];self.pool={};self.W=self.C=self.events=0
        self.limit=limit
        def decode(k):
            if k in self.pool:return self.pool[k]
            v=doc['pool'][k]
            if type(v)is int:x=v
            elif v[0]=='tuple':x=tuple(decode(a) for a in v[1])
            elif v[0]=='case':x=Case(v[1],v[3],decode(v[4]))
            else:raise ValueError(v)
            self.pool[k]=x;return x
        for k in doc['pool']:decode(k)
        self.input=decode(doc['admissions'][doc['offered'][0]])
    def pay(self,w,c=0):
        self.W+=w;self.C+=c;self.events+=1
        if self.limit is not None and self.W>self.limit:raise PriceLimit
    def invoke(self,name,args):
        d=self.defs[name];assert len(args)==len(d['parameters'])
        env={name+'.'+p:a for p,a in zip(d['parameters'],args)}
        return self.eval(name,d['root'],env)
    def eval(self,d,s,env):
        row=self.defs[d]['sites'][s];k,*a=row
        ev=lambda x:self.eval(d,x,env)
        if k=='literal':self.pay(1);return self.pool[a[0]]
        if k=='local':self.pay(1);return env[a[0]]
        if k=='let':
            v=ev(a[0]);e=env.copy();e[d+'.'+s]=v;return self.eval(d,a[1],e)
        if k=='call':
            vs=[ev(x) for x in a[1]];self.pay(1);return self.invoke(a[0],vs)
        if k=='tuple':
            vs=tuple(ev(x) for x in a[0]);j=len(vs);self.pay(sum(map(h,vs))+j+1,j+1);return vs
        if k=='case':
            x=ev(a[2]);self.pay(h(x)+2,2);return Case(a[0],a[1],x)
        if k=='case_of':
            x=ev(a[0]);
            if isinstance(x,Case) and x.name==a[1]:
                for pos,(tag,body) in enumerate(a[2]):
                    if x.tag==tag:
                        e=env.copy();e[f'{d}.{s}.b{pos}']=x.payload;return self.eval(d,body,e)
                if a[3] is not None:return ev(a[3])
            return NONE
        if k=='length':
            x=ev(a[0]);
            if isinstance(x,tuple):j=len(x);self.pay(1+bits(j),bits(j));return j
            self.pay(h(x)+1);return NONE
        if k=='get':
            x,y=ev(a[0]),ev(a[1]);
            if isinstance(x,tuple) and nat(y) and y<len(x):self.pay(2+bits(y));return x[y]
            self.pay(h(x)+h(y)+1);return NONE
        if k=='prim':
            op=a[0];x,y=[ev(z) for z in a[1]]
            if not (nat(x) and nat(y)):self.pay(h(x)+h(y)+1);return NONE
            u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
            if op=='add':z=x+y;self.pay(u+v+(m+1)+4*p+2*(m+1),bits(z));return z
            if op=='sub':z=max(0,x-y);self.pay(u+v+u+4*p+2*(m+1),bits(z));return z
            if op=='compare':self.pay(u+v+3+4*p+1+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
            raise ValueError(op)
        raise ValueError(k)
    def run(self):
        self.pay(1)
        try:return self.invoke(self.entry,[self.input]),'return'
        except PriceLimit:return None,'over-work-limit'
def measure(d,limit=None):
    m=Machine(d,limit);v,end=m.run();return v,dict(outcome=end,W=m.W,C=m.C,events=m.events)
def render(x):
    if type(x)is int:return x
    def go(y):
        if type(y)is int:return str(y)
        if isinstance(y,tuple):return '⟨'+','.join(map(go,y))+'⟩'
        if isinstance(y,Case):return y.name+'.'+str(y.tag)+'('+go(y.payload)+')'
        raise TypeError(y)
    return go(x)
def unlist(x):
    res=[]
    while x!=():
        assert isinstance(x,tuple) and len(x)==2 and type(x[0])is int,x
        y,x=x;res.append(y)
    return res
