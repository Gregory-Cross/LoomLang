"""Paper interpreter of the frozen E3 AST, not a second independent implementation."""
import json,sys,itertools,pathlib,collections
from dataclasses import dataclass
sys.setrecursionlimit(30000)
@dataclass(frozen=True)
class Case:
    name:str
    number:int
    payload:object
NONE=Case('option',0,())
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x) is int else 1
class Model:
    def __init__(self,doc):
        self.doc=doc;self.defs=doc['program']['definitions'];self.pool={}
        self.W=self.C=self.paid=0;self.rows=collections.Counter();self.calls=collections.Counter()
        def load(p):
            if p in self.pool:return self.pool[p]
            x=doc['pool'][p]
            if type(x) is int:y=x
            elif x[0]=='tuple':y=tuple(load(a) for a in x[1])
            elif x[0]=='case':y=Case(x[1],x[3],load(x[4]))
            else:raise ValueError(x)
            self.pool[p]=y;return y
        for p in doc['pool']:load(p)
        assert len(set(self.pool.values()))==len(self.pool)
    def charge(self,row,w,c=0):
        self.W+=w;self.C+=c;self.paid+=1;self.rows[row]+=1
        assert self.W<=self.doc['grant']['W'] and self.C<=self.doc['grant']['C']
    def begin(self):
        self.charge('top.entry',1)
        return self.invoke(self.doc['program']['entry'],[self.pool[self.doc['admissions'][self.doc['offered'][0]]]])
    def invoke(self,f,args):
        self.calls[f]+=1
        d=self.defs[f];assert len(args)==len(d['parameters'])
        if 'root' in d:return self.evaluate(f,d['root'],dict(zip((f+'.'+p for p in d['parameters']),args)))
        def match(p,v,bindings,r):
            if p[0]=='var':bindings[f+'.r'+str(r)+'.'+p[1]]=v;return True
            if not isinstance(v,Case) or v.name!=p[1] or v.number!=p[2]:return False
            return match(p[3][0],v.payload,bindings,r) if p[3] else v.payload==()
        for r,rule in enumerate(d['rules']):
            env={}
            if all(match(p,v,env,r) for p,v in zip(rule['patterns'],args)):return self.evaluate(f,rule['body'],env)
        raise AssertionError('unmatched')
    def evaluate(self,f,o,env):
        kind,*a=self.defs[f]['sites'][o]
        ev=lambda u:self.evaluate(f,u,env)
        if kind=='literal':self.charge('literal.read',1);return self.pool[a[0]]
        if kind=='local':self.charge('local.read',1);return env[a[0]]
        if kind=='let':
            x=ev(a[0]);return self.evaluate(f,a[1],{**env,f+'.'+o:x})
        if kind=='case_of':
            s=ev(a[0]);choice=a[1]
            if isinstance(s,Case) and s.name==choice:
                for i,(j,b) in enumerate(a[2]):
                    if s.number==j:return self.evaluate(f,b,{**env,f+'.'+o+'.b'+str(i):s.payload})
                assert a[3] is not None
                return ev(a[3])
            return NONE
        if kind=='call':
            args=[ev(v) for v in a[1]];self.charge('call.ordinary',1)
            return self.invoke(a[0],args)
        if kind=='tuple':
            vs=tuple(ev(v) for v in a[0]);self.charge('tuple.form',sum(map(h,vs))+len(vs)+1,len(vs)+1);return vs
        if kind=='case':
            v=ev(a[2]);self.charge('case.form',h(v)+2,2);return Case(a[0],a[1],v)
        if kind=='length':
            x=ev(a[0])
            if type(x) is tuple:
                n=len(x);self.charge('length.tuple',1+bits(n),bits(n));return n
            self.charge('length.wrong-kind',h(x)+1);return NONE
        if kind=='get':
            x=ev(a[0]);y=ev(a[1])
            route=('inside' if y<len(x) else 'outside') if type(x) is tuple and type(y) is int else 'wrong-kind'
            self.charge('get.'+route,h(x)+h(y)+1)
            return x[y] if route=='inside' else NONE
        assert kind=='prim'
        op=a[0];x,y=(ev(u) for u in a[1])
        if type(x) is not int or type(y) is not int:self.charge(op+'.wrong-kind',h(x)+h(y)+1);return NONE
        a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
        if op=='add':z=x+y;self.charge('add.natural',a+b+3*(m+1)+4*p,bits(z));return z
        if op=='sub':z=max(x-y,0);self.charge('sub.natural',2*a+b+4*p+2*(m+1),bits(z));return z
        assert op=='compare'
        self.charge('compare.same-width' if a==b else 'compare.different-width',a+b+4+4*p+2*m*(a==b),2)
        return Case('order',0 if x<y else 1 if x==y else 2,())
def model(doc):
    m=Model(doc);ans=m.begin()
    return {'answer':ans if type(ans) is int else repr(ans),'paid':m.paid,'W':m.W,'C':m.C,
            'rows':dict(m.rows),'calls':dict(m.calls)}
if __name__=='__main__':
    for p in sys.argv[1:]:print(pathlib.Path(p).name,json.dumps(model(json.loads(pathlib.Path(p).read_bytes())),sort_keys=True))
