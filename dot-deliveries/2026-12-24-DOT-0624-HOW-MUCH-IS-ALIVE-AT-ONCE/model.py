"""Independent logical ownership model of 0563 A/A/A, benign unmarked math only.
Does not implement a4-live admission, E4 tariffs, records, refusals, or machine allocation.
"""
from dataclasses import dataclass,field

@dataclass(eq=False)
class V:
    kind:str
    data:object
    cells:int=0
    children:tuple=()

@dataclass
class Frame:
    name:str
    env:dict
    waiting:list=field(default_factory=list)
    suspended:bool=False

class Jump(Exception):
    def __init__(self,args):self.args_values=args

class Unsupported(Exception):pass

def bits(x):return max(1,x.bit_length())

def natural(n):return V('nat',n)

def tup(xs):return V('tuple',None,0,tuple(xs))

def case(c,j,p):return V('case',(c,j),0,(p,))

def content(v):
    if v.kind=='nat':return v.data
    if v.kind=='tuple':return '⟨'+','.join(map(str,(content(x) for x in v.children)))+'⟩'
    if v.kind=='case':return f'{v.data[0]}.{v.data[1]}({content(v.children[0])})'
    raise Unsupported('value kind')

class Model:
    def __init__(self,doc):
        self.doc=doc; self.ds=doc['program']['definitions']; self.pool={}; self.frames=[]; self.peak=0; self.C=0; self.steps=0; self.formations=0;self.max_frames=0;self.max_values=0
        self.empty=tup([]);self.none=case('option',0,self.empty)
        for k in doc['pool']:self.decode(k)
    def decode(self,k):
        if k in self.pool:return self.pool[k]
        v=self.doc['pool'][k]
        if type(v)is int:r=natural(v)
        elif v[0]=='tuple':r=tup(self.decode(x) for x in v[1])
        elif v[0]=='case':r=case(v[1],v[3],self.decode(v[4]))
        elif v[0]=='natural':r=natural(sum((t=='1')<<i for i,t in enumerate(v[2])))
        else:raise Unsupported('pool kind')
        self.pool[k]=r;return r
    def sizes(self):
        seen=set(); todo=[v for f in self.frames for v in [*f.env.values(),*f.waiting]]; cells=0
        while todo:
            v=todo.pop()
            if v in seen:continue
            seen.add(v);cells+=v.cells;todo.extend(v.children)
        calls=sum(1+(len(f.env)+len(f.waiting) if f.suspended else 0) for f in self.frames)
        return cells,calls
    def check(self,g):
        self.steps+=1
        if self.steps>100000:raise Unsupported('model step cap')
        if g>0:
            a,c=self.sizes();self.peak=max(self.peak,a+c+g);self.max_values=max(self.max_values,a)
    def formed(self,kind,data,cells,children=()):
        self.check(cells);self.C+=cells;self.formations+=1;return V(kind,data,cells,tuple(children))
    def op(self,op,args):
        a,b=args
        if a.kind!='nat' or b.kind!='nat':self.check(0);return self.none
        x,y=a.data,b.data
        if op=='compare':return self.formed('case',('order',0 if x<y else 1 if x==y else 2),2,(self.empty,))
        if op=='divmod':
            if y==0:return self.formed('tuple',None,3,(natural(0),a))
            q,r=divmod(x,y);c=bits(q)+bits(r)+3;self.check(c);self.C+=c;self.formations+=3
            return V('tuple',None,3,(V('nat',q,bits(q)),V('nat',r,bits(r))))
        if op=='add':z=x+y
        elif op=='sub':z=max(0,x-y)
        elif op=='mul':z=x*y
        elif op in ('and','band'):z=x&y
        elif op in ('or','bor'):z=x|y
        elif op in ('xor','bxor'):z=x^y
        elif op=='shr':z=x>>y
        elif op=='shl':
            if y>128:raise Unsupported('small-panel width cap')
            z=x<<y
        else:raise Unsupported('primitive not modeled')
        if bits(z)>4096:raise Unsupported('small-panel width cap')
        return self.formed('nat',z,bits(z))
    def match(self,p,v,env,prefix):
        if p[0]=='var':env[prefix+p[1]]=v;return True
        if p[0]=='con':
            if v.kind!='case' or v.data!=(p[1],p[2]):return False
            sub=p[3]
            if len(sub)==0:return True
            if len(sub)==1:return self.match(sub[0],v.children[0],env,prefix)
            raise Unsupported('multi-pattern case')
        if p[0]=='tuple':return v.kind=='tuple' and len(v.children)==len(p[1]) and all(self.match(a,b,env,prefix) for a,b in zip(p[1],v.children))
        raise Unsupported('pattern outside subset')
    def invoke(self,name,args):
        d=self.ds[name]; f=Frame(name,{});self.frames.append(f);self.max_frames=max(self.max_frames,len(self.frames))
        try:
            while True:
                f.env={name+'.'+k:v for k,v in zip(d['parameters'],args)};f.waiting=[]
                if 'root'in d:body=d['root']
                else:
                    body=None
                    for j,r in enumerate(d['rules']):
                        bindings={}
                        if all(self.match(p,v,bindings,name+f'.r{j}.') for p,v in zip(r['patterns'],args)):
                            f.env.update(bindings);body=r['body'];break
                    if body is None:raise Unsupported('unmatched call')
                try:return self.eval(f,d,body,True)
                except Jump as e:args=e.args_values
        finally:self.frames.pop()
    def children(self,f,d,sites):
        start=len(f.waiting)
        for s in sites:f.waiting.append(self.eval(f,d,s,False))
        return start,f.waiting[start:]
    def eval(self,f,d,s,tail=False):
        a=d['sites'][s];op=a[0]
        if op=='local':self.check(0);return f.env[a[1]]
        if op=='literal':self.check(0);return self.pool[a[1]]
        if op=='let':
            key=f.name+'.'+s;f.env[key]=self.eval(f,d,a[1],False)
            try:return self.eval(f,d,a[2],tail)
            finally:f.env.pop(key,None)
        if op=='case_of':
            subject=self.eval(f,d,a[1],False)
            if subject.kind!='case' or subject.data[0]!=a[2]:return self.none
            for pos,(j,s2) in enumerate(a[3]):
                if j==subject.data[1]:
                    # lexical arm name: actual JSON references identify binder by site or name.
                    key=f.name+'.'+s+'.b'+str(pos)
                    f.env[key]=subject.children[0]
                    # Most source branches never read payload. In generated source, known convention is checked separately.
                    try:return self.eval(f,d,s2,tail)
                    finally:f.env.pop(key,None)
            if a[4] is None:raise Unsupported('no branch')
            return self.eval(f,d,a[4],tail)
        if op=='call':
            old,vs=self.children(f,d,a[2]);callee=a[1]
            if tail and callee==f.name:
                self.check(0);del f.waiting[old:];raise Jump(vs)
            self.check(1+len(f.env)+old);del f.waiting[old:];f.suspended=True
            try:return self.invoke(callee,vs)
            finally:f.suspended=False
        if op=='prim':
            old,vs=self.children(f,d,a[2]);v=self.op(a[1],vs); del f.waiting[old:];return v
        if op=='tuple':
            old,vs=self.children(f,d,a[1]);v=self.formed('tuple',None,1+len(vs),vs);del f.waiting[old:];return v
        if op=='case':
            old,vs=self.children(f,d,[a[3]]);v=self.formed('case',(a[1],a[2]),2,vs);del f.waiting[old:];return v
        if op=='get':
            old,vs=self.children(f,d,a[1:]);t,i=vs;self.check(0);v=t.children[i.data] if t.kind=='tuple' and i.kind=='nat' and i.data<len(t.children) else self.none;del f.waiting[old:];return v
        if op=='length':
            old,vs=self.children(f,d,[a[1]]);t=vs[0];v=self.formed('nat',len(t.children),bits(len(t.children))) if t.kind=='tuple' else self.none;del f.waiting[old:];return v
        raise Unsupported('site kind')
    def run(self):
        x=self.pool[self.doc['admissions'][self.doc['offered'][0]]];self.check(1)
        result=self.invoke(self.doc['program']['entry'],[x]);return dict(result=content(result),peak=self.peak,C=self.C,modeled_events=self.steps,formed_blocks=self.formations,max_frames=self.max_frames)
