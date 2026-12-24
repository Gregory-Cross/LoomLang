"""Page-only logical ownership model. This is a small expression language, not admission."""
from dataclasses import dataclass,field
@dataclass(eq=False)
class Value:
    kind:str
    data:object
    formed:bool=False
    @property
    def children(self):
        return self.data if self.kind=='tuple' else self.data[3:] if self.kind=='case' else ()
    @property
    def cells(self):
        if not self.formed:return 0
        if self.kind=='nat':return max(1,self.data.bit_length())
        return 1+len(self.data) if self.kind=='tuple' else 2
def nat(i,formed=False):return Value('nat',i,formed)
def tup(v,formed=False):return Value('tuple',tuple(v),formed)
def case(choice,count,tag,v,formed=False):return Value('case',(choice,count,tag,v),formed)
@dataclass
class Frame:
    slots:dict=field(default_factory=dict)
    def put(self,v):
        k=max(self.slots,default=-1)+1
        self.slots[k]=v;return k
    def drop(self,k):del self.slots[k]
class Refused(Exception):pass
class Jump(Exception):
    def __init__(self,vals):self.vals=vals
class Count:
    def __init__(self,defs,L=10**100):
        self.defs=defs;self.L=L;self.frames=[];self.checks=[];self.peak=0
    def size(self):
        stack=[v for f in self.frames for v in f.slots.values()]
        seen=set();values=0
        while stack:
            v=stack.pop()
            if v in seen:continue
            seen.add(v);values+=v.cells;stack.extend(v.children)
        return values,len(self.frames)+sum(len(f.slots) for f in self.frames[:-1])
    def check(self,g):
        if not g:return
        a,b=self.size();p=a+b+g;ok=p<=self.L
        self.checks.append((a,b,g,ok))
        if not ok:raise Refused
        self.peak=max(self.peak,p)
    def start(self,vals):
        try:
            self.check(1);return self.call('main',vals)
        except Refused:return None
    def call(self,name,vals):
        f=Frame();self.frames.append(f)
        while True:
            f.slots.clear()
            names,body=self.defs[name];env={n:f.put(v) for n,v in zip(names,vals)}
            try:
                k=self.eval(body,env,name,True)
                result=f.slots[k];self.frames.pop();return result
            except Jump as e:vals=e.vals
    def eval(self,e,env,name,tail=False):
        f=self.frames[-1];op=e[0]
        if op=='v':return f.put(f.slots[env[e[1]]])
        if op=='n':return f.put(nat(e[1]))
        if op=='let':
            k=self.eval(e[2],env,name);r=self.eval(e[3],{**env,e[1]:k},name,tail);f.drop(k);return r
        if op=='ifcase':
            k=self.eval(e[1],env,name);v=f.slots[k]
            if v.kind=='case' and v.data[2]==1:
                b=f.put(v.data[3]);f.drop(k);r=self.eval(e[3],{**env,e[2]:b},name,tail);f.drop(b);return r
            f.drop(k);return self.eval(e[4],env,name,tail)
        if op=='call':
            ks=[self.eval(c,env,name) for c in e[2:]];vals=[f.slots[k] for k in ks]
            if tail and e[1]==name:raise Jump(vals)
            self.check(1+len(f.slots)-len(ks))
            for k in ks:f.drop(k)
            return f.put(self.call(e[1],vals))
        ks=[self.eval(c,env,name) for c in e[1:]];vs=[f.slots[k] for k in ks]
        g=0
        if op=='tuple':r=tup(vs,True);g=r.cells
        elif op=='some':r=case('option',2,1,vs[0],True);g=2
        elif op=='get':r=vs[0].data[vs[1].data] if vs[0].kind=='tuple' and 0<=vs[1].data<len(vs[0].data) else nat(0)
        elif op=='len':r=nat(len(vs[0].data),True);g=r.cells
        elif op=='add':r=nat(vs[0].data+vs[1].data,True);g=r.cells
        elif op=='div':
            if vs[1].data:
                q,s=divmod(vs[0].data,vs[1].data);a,b=nat(q,True),nat(s,True);r=tup([a,b],True);g=a.cells+b.cells+r.cells
            else:r=case('option',2,0,tup([]))
        else:raise ValueError(e)
        self.check(g);k=f.put(r)
        for a in ks:f.drop(a)
        return k
if __name__=='__main__':
    x=('v','x');u=('tuple',x)
    for body in [('let','a',('tuple',x,x),('tuple',('v','a'),('v','a'))),('get',('tuple',u,u),('n',0)),('let','a',u,('call','i',x)),('ifcase',('some',x),'p',('tuple',('v','p')),('n',0)),('len',u)]:
        c=Count({'main':(['x'],body),'i':(['y'],('v','y'))});c.start([nat(7)]);print(c.checks,c.peak)
