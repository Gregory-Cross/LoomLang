"""Small mathematical logical holdings model. Healthy terminating inputs only.
No enforcement, observer/allowance alteration, or internal-record publication.
The model walks the resolved program and accumulates maxima, not event lists.
"""
from collections import Counter
from itertools import product
import json,sys
from pathlib import Path
sys.setrecursionlimit(4000)
OPTIONS=list(product((0,1),repeat=3)) # release final transfer, last-read, count waiting names
class V:
    def __init__(self,kind,x,cells=0,children=()):
        self.kind=kind;self.x=x;self.cells=cells;self.children=tuple(children)
    def out(self):
        if self.kind=='nat':return self.x
        if self.kind=='tup':return [a.out() for a in self.children]
        return (self.x[0],self.x[1],self.children[0].out())
class Binding:
    def __init__(self,i,value):self.i=i;self.value=value
class Frame:
    def __init__(self,name,env):self.name=name;self.env=env;self.pending=[];self.visible=[True,True];self.future=set()
class Model:
    def __init__(self,doc,reads=None,prospective=False):
        self.doc=doc;self.defs=doc['program']['definitions'];self.pool={};self.prospective=prospective;self.memo={}
        self.counting=reads is not None;self.reads=Counter() if reads is None else reads.copy()
        self.serial=0;self.frames=[];self.peaks=[0]*8;self.events=0
        self.cap=150000
        self.empty=V('tup',None);self.none=V('case',('option',0),(0),[self.empty])
    def root(self,k):
        if k in self.pool:return self.pool[k]
        v=self.doc['pool'][k]
        if type(v) is int:r=V('nat',v)
        elif v[0]=='tuple':r=V('tup',None,0,[self.root(x) for x in v[1]])
        elif v[0]=='case':r=V('case',(v[1],v[3]),0,[self.root(v[4])])
        elif v[0]=='natural':r=V('nat',sum(int(x)<<i for i,x in enumerate(v[2])))
        else:raise ValueError('pool value')
        self.pool[k]=r;return r
    def binder(self,v):
        self.serial+=1;return Binding(self.serial,v)
    @staticmethod
    def cells(vs):
        stack=list(vs);seen=set();total=0
        while stack:
            v=stack.pop()
            if v in seen:continue
            seen.add(v);total+=v.cells;stack.extend(v.children)
        return total
    def holders(self,f,last):
        return [b.value for key,b in f.env.items() if not last or (key in f.future if self.prospective else self.reads[b.i]>0)]
    def tick(self,growth=0,call=None,entry=False):
        self.events+=1
        if self.events>self.cap:raise OverflowError('model event cap')
        if not self.counting:return
        active=self.frames[-1] if self.frames else None
        for ix,(release,last,names) in enumerate(OPTIONS):
            live=[f for f in self.frames if f.visible[release]]
            vs=[];waiting=0
            for f in live:
                owned=self.holders(f,last)
                vs+=owned+f.pending
                if f is not active and names:waiting+=len(owned)+len(f.pending)
            ask=growth
            if entry:ask+=1
            if call is not None:
                target,tail,arity=call
                replace=tail and (target==active.name or release)
                if not replace:
                    ask+=1
                    if names:ask+=len(self.holders(active,last))+len(active.pending)-arity
            p=self.cells(vs)+len(live)+waiting+ask
            self.peaks[ix]=max(self.peaks[ix],p)
    def pool_lit(self,k):return self.root(k)
    def nat(self,x):return V('nat',x,max(1,x.bit_length()))
    def formed_tup(self,xs):return V('tup',None,len(xs)+1,xs)
    def formed_case(self,c,j,x):return V('case',(c,j),2,(x,))
    def pattern(self,p,v,env):
        if p[0]=='var':env[p[1]]=v;return True
        if p[0]!='con' or v.kind!='case' or v.x!=(p[1],p[2]):return False
        a=v.children[0]
        if not p[3]:return a.kind=='tup' and not a.children
        return self.pattern(p[3][0],a,env)
    def invoke(self,d,args):
        z=self.defs[d]
        if len(args)!=len(z['parameters']):raise ValueError('arity')
        if 'root' in z:
            env={d+'.'+x:self.binder(v) for x,v in zip(z['parameters'],args)}
            root=z['root']
        else:
            for j,r in enumerate(z['rules']):
                bound={};ok=all(self.pattern(p,v,bound) for p,v in zip(r['patterns'],args))
                if ok:
                    env={d+'.'+x:self.binder(v) for x,v in zip(z['parameters'],args)}
                    env.update({d+'.r'+str(j)+'.'+x:self.binder(v) for x,v in bound.items()})
                    root=r['body'];break
            else:raise ValueError('no rule selected')
        f=Frame(d,env);self.frames.append(f)
        try:return self.eval(d,root,f,True)
        finally:self.frames.pop()
    def possible_reads(self,d,s):
        # A written local contributes its own binding name. Follow only the
        # syntax in this frame, never a callee. The union is over branches not
        # selected yet; an actual selected branch is handled by eval.
        key=(d,s)
        if key in self.memo:return self.memo[key]
        z=self.defs[d]['sites'][s];op=z[0]
        if op=='local':r={z[1]}
        elif op=='literal':r=set()
        elif op=='case_of':r=set().union(*(self.possible_reads(d,t) for t in [z[1]]+[a for _,a in z[3]]+([z[4]] if z[4] is not None else [])))
        else:
            if op in ('call','prim'):nodes=z[2]
            elif op=='tuple':nodes=z[1]
            elif op=='case':nodes=[z[3]]
            elif op in ('let','get','add','sub'):nodes=z[1:]
            elif op=='length':nodes=[z[1]]
            else:raise ValueError('unsupported form')
            r=set().union(*(self.possible_reads(d,t) for t in nodes))
        self.memo[key]=r;return r
    def eval(self,d,s,f,tail):
        z=self.defs[d]['sites'][s];op=z[0]
        def E(x,more=()):
            old=f.future
            f.future=old.union(*(self.possible_reads(d,t) for t in more))
            try:return self.eval(d,x,f,False)
            finally:f.future=old
        if op=='local':
            b=f.env[z[1]]
            old=f.future;f.future=old|{z[1]}
            self.tick();f.future=old
            self.reads[b.i]+=(-1 if self.counting else 1)
            return b.value
        if op=='literal':
            self.tick();return self.pool_lit(z[1])
        if op=='let':
            v=E(z[1],[z[2]]);k=d+'.'+s;f.env[k]=self.binder(v)
            try:return self.eval(d,z[2],f,tail)
            finally:del f.env[k]
        if op=='case_of':
            v=E(z[1],[a for _,a in z[3]]+([z[4]] if z[4] is not None else []))
            if v.kind!='case' or v.x[0]!=z[2]:return self.none
            for i,(j,node) in enumerate(z[3]):
                if j==v.x[1]:
                    k=d+'.'+s+'.b'+str(i);f.env[k]=self.binder(v.children[0])
                    try:return self.eval(d,node,f,tail)
                    finally:del f.env[k]
            return self.eval(d,z[4],f,tail) if z[4] is not None else self.none
        if op in ('call','prim'):nodes=z[2]
        elif op=='tuple':nodes=z[1]
        elif op=='case':nodes=[z[3]]
        elif op in ('length',):nodes=[z[1]]
        elif op in ('get','add','sub'):nodes=z[1:]
        else:raise ValueError('unsupported healthy site: '+op)
        start=len(f.pending);args=[]
        for ix,node in enumerate(nodes):
            a=E(node,nodes[ix+1:]);args.append(a);f.pending.append(a)
        if op=='call':
            self.tick(call=(z[1],tail,len(args)))
            del f.pending[start:]
            saved=f.visible[:]
            if tail:
                if z[1]==d:f.visible=[False,False]
                else:f.visible[1]=False
            try:return self.invoke(z[1],args)
            finally:f.visible=saved
        if op=='tuple':out=self.formed_tup(args)
        elif op=='case':out=self.formed_case(z[1],z[2],args[0])
        elif op=='length':out=self.nat(len(args[0].children)) if args[0].kind=='tup' else self.none
        elif op=='get':
            t,i=args;out=t.children[i.x] if t.kind=='tup' and i.kind=='nat' and i.x<len(t.children) else self.none
        else:
            p=z[1] if op=='prim' else op;a,b=args
            if a.kind!='nat' or b.kind!='nat':out=self.none
            else:
                x,y=a.x,b.x
                if p=='compare':out=self.formed_case('order',int(x>=y)+int(x>y),self.empty)
                elif p=='divmod':
                    if y==0:out=self.none
                    else:out=self.formed_tup([self.nat(x//y),self.nat(x%y)])
                else:
                    funcs={'add':lambda:x+y,'sub':lambda:max(0,x-y),'mul':lambda:x*y,'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y,'shl':lambda:x<<y,'shr':lambda:x>>y}
                    if p not in funcs:raise ValueError('unknown primitive')
                    out=self.nat(funcs[p]())
        # New cells only; reads/get can alias already existing formed values.
        growth=0
        if op not in ('get',) and out is not self.none:
            growth=out.cells
            if op=='prim' and z[1]=='divmod':growth+=sum(x.cells for x in out.children)
        self.tick(growth)
        del f.pending[start:]
        return out
    def run(self):
        self.tick(entry=True)
        a=self.root(self.doc['admissions'][self.doc['offered'][0]])
        v=self.invoke(self.doc['program']['entry'],[a])
        return v.out()
def count(doc,prospective=True):
    a=Model(doc);r=a.run()
    b=Model(doc,a.reads,prospective=prospective);s=b.run()
    assert r==s and a.events==b.events and not any(b.reads.values())
    return {'peaks':b.peaks,'events':b.events,'result':s}
if __name__=='__main__':
    print(json.dumps(count(json.loads(Path(sys.argv[1]).read_text())),separators=(',',':')))
