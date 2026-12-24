"""Bounded plain E3 abstract-instruction model. Not actual C or actual record bytes."""
from dataclasses import dataclass,field
import collections,hashlib,json,random,sys

MAX=(1<<62)-1
@dataclass(frozen=True)
class V:
    name:str
    kind:str
    data:object
@dataclass(frozen=True)
class E:
    v:V
    paid:tuple
    origin:tuple=()
    role:str='temp'
    bound:int=0
    payer:int=0
    assigned:bool=False
@dataclass
class N:
    s:str
    op:str
    a:tuple=()
    x:object=None
@dataclass
class Program:
    defs:dict
    pool:dict
    grant:tuple
    cut:object
    sample:tuple
def bits(n):return max(1,n.bit_length())
def width(v):return bits(v.data) if v.kind=='nat' else 1
def contents(v):return (v.kind,v.data if v.kind=='nat' else (v.data[0],v.data[1],contents(v.data[2])) if v.kind=='case' else tuple(map(contents,v.data)))
def qop(op,vs,x=None):
    if op in ('entry','local','lit','call'):return (1,0)
    if op in ('tuple','case'):return (sum(map(width,vs))+len(vs)+1,len(vs)+1)
    if op=='length':
        v=vs[0];return (1+bits(len(v.data)),bits(len(v.data))) if v.kind=='tuple' else (width(v)+1,0)
    if op=='get':return (width(vs[0])+width(vs[1])+1,0)
    a,b=map(width,vs);m=max(a,b);p=bits(2*(a+b+2))
    if any(v.kind!='nat' for v in vs):return (a+b+1,0)
    x,y=(v.data for v in vs)
    if op=='add':return (a+b+(m+1)+4*p+2*(m+1),bits(x+y))
    if op=='sub':return (a+b+a+4*p+2*(m+1),bits(max(0,x-y)))
    if op=='compare':return (a+b+3+4*p+1+(2*m if a==b else 0),2)
    raise ValueError(op)
def result(op,vs,x,formation,pool):
    if op=='tuple':return V(formation,'tuple',tuple(vs))
    if op=='case':return V(formation,'case',(x[0],x[1],vs[0]))
    if op=='length':return V(formation,'nat',len(vs[0].data)) if vs[0].kind=='tuple' else pool['none']
    if op=='get':
        a,b=vs
        return a.data[b.data] if a.kind=='tuple' and b.kind=='nat' and b.data<len(a.data) else pool['none']
    if any(v.kind!='nat' for v in vs):return pool['none']
    a,b=(v.data for v in vs)
    if op=='add':return V(formation,'nat',a+b)
    if op=='sub':return V(formation,'nat',max(0,a-b))
    if op=='compare':return V(formation,'case',('order',(a>b)-(a<b)+1,pool['empty']))
    raise ValueError(op)
class Cut(Exception):pass
class Tail(Exception):
    def __init__(self,args):self.argsv=args
def line(kind,*xs):return (kind,*xs)
class Ref:
    """Independent tree walk, normalized abstract trace only."""
    def __init__(self,p):
        self.p=p;self.trace=[];self.spent=[0,0];self.prefix=0;self.activation=0;self.formed=0
        self.visits=collections.Counter();self.subjects=[];self.stop=None;self.sample=None
    def reach(self,s):self.visits[s]+=1;return self.visits[s]
    def emit(self,*a):self.trace.append(a)
    def cut(self,cause,s,v,edge):
        self.stop=(cause,s,v,edge)
        for q in reversed(self.subjects):self.emit('analysis-cut',q,self.stop)
        raise Cut
    def pay(self,n,act,operands=(),value=None,call=False,tail=False,depth=1):
        v=self.reach(n.s);op=n.op;vs=tuple(e.v for e in operands);quote=qop(op,vs,n.x)
        paid=(self.activation+1 if op=='entry' else act,n.s,v,self.prefix+1)
        stage='commit'
        if self.p.cut==(n.s,v,'before'):stage='before'
        elif self.spent[0]+quote[0]>self.p.grant[0]:stage='work'
        elif self.spent[1]+quote[1]>self.p.grant[1]:stage='construction'
        elif self.p.cut==(n.s,v,'hold'):stage='hold'
        elif call and not tail and depth==64:stage='guard'
        if stage!='commit':
            self.emit('event',act,n.s,v,op,tuple((e.v,e.paid,e.origin) for e in operands),None if stage=='before' else quote,stage,None,tuple(self.spent),self.prefix)
            self.cut(stage,n.s,v,stage)
        if call or op=='entry':self.activation+=1
        if op not in ('entry','local','lit','call'):
            value=result(op,vs,n.x,'f'+str(self.formed+1),self.p.pool)
            if value.name=='f'+str(self.formed+1):self.formed+=1
        self.spent[0]+=quote[0];self.spent[1]+=quote[1];self.prefix+=1
        if (n.s,v)==self.p.sample:self.sample=(quote,tuple(self.spent))
        self.emit('event',act,n.s,v,op,tuple((e.v,e.paid,e.origin) for e in operands),quote,'commit',value,tuple(self.spent),self.prefix)
        if self.p.cut==(n.s,v,'after'):self.cut('after',n.s,v,'after')
        return E(value,paid) if value is not None else paid
    def ev(self,n,env,act,depth,current,last=False):
        op=n.op
        if op=='local':return self.pay(n,act,value=env[n.x].v)
        if op=='lit':return self.pay(n,act,value=self.p.pool[n.x])
        if op=='let':
            a=self.ev(n.a[0],env,act,depth,current)
            self.emit('bind',act,n.s,a.v,a.paid,self.prefix)
            return self.ev(n.a[1],env|{n.x:a},act,depth,current,last)
        if op=='analysis':
            v=self.reach(n.s);q=(act,n.s,v,self.prefix);self.subjects.append(q);self.emit('enter',q)
            a=self.ev(n.a[0],env,act,depth,current)
            self.subjects.pop();choice,alts,otherwise=n.x
            if a.v.kind=='case' and a.v.data[0]==choice:
                tag=a.v.data[1];k=next((j for j,(t,_) in enumerate(alts) if t==tag),len(alts))
                if k<len(alts):
                    child=a.v.data[2];self.emit('select',q,k,a.v,child)
                    return self.ev(n.a[k+1],env|{alts[k][1]:E(child,(),a.paid,'branch',self.prefix)},act,depth,current,last)
                assert otherwise;self.emit('select',q,k,a.v,None)
                return self.ev(n.a[-1],env,act,depth,current,last)
            self.emit('select',q,len(alts)+int(otherwise),a.v,self.p.pool['none'])
            return E(self.p.pool['none'],a.paid,('none',*q))
        if op=='call':
            args=tuple(self.ev(a,env,act,depth,current) for a in n.a)
            tail=last and n.x==current
            pay=self.pay(n,act,args,call=True,tail=tail,depth=depth)
            if tail:raise Tail(args)
            v=self.body(n.x,args,self.activation,depth+1)
            return E(v.v,pay)
        args=tuple(self.ev(a,env,act,depth,current) for a in n.a)
        return self.pay(n,act,args)
    def body(self,f,args,act,depth):
        ps,body=self.p.defs[f]
        while True:
            try:return self.ev(body,dict(zip(ps,args)),act,depth,f,True)
            except Tail as t:args=t.argsv;act=self.activation
    def run(self):
        try:
            root=N('entry','entry')
            a=self.pay(root,0,value=self.p.pool['input'])
            v=self.body('d',(a,),self.activation,1).v
            self.emit('projection','value',v,tuple(self.spent),self.sample)
        except Cut:self.emit('projection','stop',self.stop,tuple(self.spent),self.sample)
        return self.trace
@dataclass
class Block:
    name:str;kind:str;data:object;refs:int;pool:bool=False;state:str='live';owned:int=0
@dataclass
class T:
    b:int;holder:tuple;act:int;paid:tuple;origin:tuple=();role:str='temp';bound:int=0;payer:int=0;assigned:bool=False;gen:int=0
@dataclass
class Frame:
    i:int;definition:str;act:int;level:int;bound:int;origin:tuple;cells:dict=field(default_factory=dict);env:dict=field(default_factory=dict);code:object=None
class Compiler:
    """Independent abstract instructions, no emitter/parser import."""
    def __init__(self,p):
        self.code={};self.landing={}
        for name,(params,body) in p.defs.items():
            self.next=len(params);env={x:i for i,x in enumerate(params)};dest=self.fresh()
            z=self.expr(body,env,name,True,dest);z.append(('ret',dest))
            self.code[name]=(len(params),self.next,z)
    def fresh(self):i=self.next;self.next+=1;return i
    def expr(self,n,env,f,last,d=None,landing=None):
        if d is None:d=self.fresh()
        if landing and n.op not in ('let','analysis'):self.landing[id(n)]=landing
        if n.op=='local':return [('read',n,env[n.x],d)]
        if n.op=='lit':return [('lit',n,d)]
        if n.op=='let':
            a=self.fresh();b=self.fresh()
            return self.expr(n.a[0],env,f,False,a)+[('bind',n,a,b)]+self.expr(n.a[1],env|{n.x:b},f,last,d,landing)+[('release',b)]
        if n.op=='analysis':
            a=self.fresh();choice,alts,other=n.x;arms=[]
            for j,(_,name) in enumerate(alts):
                b=self.fresh();arms.append((b,self.expr(n.a[j+1],env|{name:b},f,last,d,landing)+[('release',b)]))
            otherwise=self.expr(n.a[-1],env,f,last,d,landing) if other else None
            return [('enter',n)]+self.expr(n.a[0],env,f,False,a,landing)+[('select',n,a,d,arms,otherwise)]
        cs=[];z=[('open',n)] if n.op=='call' else []
        for i,a in enumerate(n.a):
            c=self.fresh();cs.append(c);z+=self.expr(a,env,f,False,c,(n.s,i) if n.op=='call' else None)
            if n.op=='call':z.append(('land',n,i,c))
        if n.op=='call':
            return z+[('call',n,tuple(cs),d,last and n.x==f,tuple(sorted(env.values(),reverse=True)))]
        return z+[('op',n,tuple(cs),d)]+[('release',c) for c in reversed(cs)]
class Machine:
    """Concrete abstract machine. Invariants checked at each explicit microstep."""
    def __init__(self,p,trace,compiled):
        self.p=p;self.reftrace=trace;self.compiled=compiled;self.trace=[];self.frames=[];self.t={};self.blocks={};self.names={}
        self.next_ticket=0;self.next_block=0;self.next_frame=0;self.visits=collections.Counter();self.spent=[0,0];self.prefix=0;self.formed=0;self.activation=0
        self.sets=[];self.subjects=[];self.transit={};self.alias={};self.mix={};self.pending_drop=collections.Counter();self.pending_add=collections.Counter()
        self.expected={};self.phase='init';self.stop=None;self.controlled=False;self.sample=None;self.latest=(0,0);self.checks=0;self.phases=collections.Counter();self.result=None
        self.pool={}
        for k,v in p.pool.items():self.pool[k]=self.add_pool(v)
        self.check('fresh')
    def add_pool(self,v):
        if v.name in self.names:return self.names[v.name]
        data=v.data if v.kind=='nat' else tuple(self.add_pool(x) for x in v.data) if v.kind=='tuple' else (v.data[0],v.data[1],self.add_pool(v.data[2]))
        b=self.next_block;self.next_block+=1;self.names[v.name]=b;self.blocks[b]=Block(v.name,v.kind,data,1,True,'live',len(self.slots_of(v.kind,data)))
        for q in self.slots(b):self.blocks[q].refs+=1
        return b
    @staticmethod
    def slots_of(kind,data):return () if kind=='nat' else data if kind=='tuple' else (data[2],)
    def slots(self,b):x=self.blocks[b];return self.slots_of(x.kind,x.data)
    def value(self,b):
        x=self.blocks[b];data=x.data if x.kind=='nat' else tuple(self.value(k) for k in x.data) if x.kind=='tuple' else (x.data[0],x.data[1],self.value(x.data[2]))
        return V(x.name,x.kind,data)
    def holder(self,F,c):return (F.i,c)
    def get(self,F,c):
        t=self.t[F.cells[c]];assert t.holder==(F.i,c) and t.act==F.act
        return t
    def sem(self,t):return E(self.value(t.b),t.paid,t.origin,t.role,t.bound,t.payer,t.assigned)
    def check(self,phase):
        self.checks+=1;self.phases[phase]+=1
        assert 0<=self.prefix<=MAX and 0<=self.activation<=MAX and self.formed<=self.prefix and all(v<=MAX for v in self.visits.values())
        assert len(self.frames)<=64 and all(f.level==i+1 for i,f in enumerate(self.frames))
        assert all(a<=b for a,b in zip(self.spent,self.p.grant))
        assert len(self.t)<256 and len(self.sets)<64 and sum(len(s[2]) for s in self.sets)<256 and len(self.subjects)<64
        holders={}
        for f in self.frames:
            assert set(f.cells)<=set(range(self.compiled.code[f.definition][1]))
            for c,t in f.cells.items():
                h=(f.i,c);assert h not in holders;holders[h]=t
        if self.result is not None:holders[(-1,0)]=self.result
        # Alias entries are not owners. During one explicit move, destination copy may temporarily alias its source.
        for h, tid in self.alias.items():
            if h in holders:assert holders[h]==tid;del holders[h]
            assert tid in self.t
        for tid,h in self.transit.items():
            assert h not in holders and tid in self.t and self.t[tid].holder==h
            holders[h]=tid
        assert len(holders)==len(self.t)==len(set(holders.values()))
        assert set(holders)==set(self.expected)
        for h,tid in holders.items():
            t=self.t[tid];assert t.holder==h and self.blocks[t.b].state=='live'
            assert self.sem(t)==self.expected[h],(phase,h,self.sem(t),self.expected[h])
            if h[0]>=0 and tid not in self.transit:
                fr=next(f for f in self.frames if f.i==h[0]);assert t.act in ({fr.act,self.mix[fr.i]} if fr.i in self.mix else {fr.act})
            if h[0]==-1:assert t.act==0
        refs=collections.Counter(t.b for t in self.t.values());refs.update(self.pending_drop)
        for b,x in self.blocks.items():
            if x.pool:refs[b]+=1
            if x.state in ('live','dying'):
                for child in self.slots(b)[:x.owned]:
                    if child is not None:refs[child]+=1
        # A pending acquisition is a slot published but ref increment not yet made.
        refs.subtract(self.pending_add)
        for b,x in self.blocks.items():
            if x.state=='live': assert x.refs==refs[b] and x.refs>=0
            else:assert x.state in ('private','dying') and refs[b]==0
        assert self.trace==self.reftrace[:len(self.trace)]
        if self.stop and self.stop[0] in ('before','hold','guard'):assert self.controlled
    def emit(self,*x):
        self.trace.append(x);self.check('send')
    def newblock(self,v):
        if v.name in self.names:
            b=self.names[v.name];return b,self.blocks[b].state=='private'
        data=v.data if v.kind=='nat' else tuple(self.names[z.name] for z in v.data) if v.kind=='tuple' else (v.data[0],v.data[1],self.names[v.data[2].name])
        b=self.next_block;self.next_block+=1;self.names[v.name]=b;self.blocks[b]=Block(v.name,v.kind,data,0,False,'private',0)
        self.check('stage-private');return b,True
    def put(self,F,c,v,pay,origin=(),role='temp',bound=0):
        h=self.holder(F,c);assert c not in F.cells
        b,new=self.newblock(v);tid=self.next_ticket;self.next_ticket+=1
        x=self.blocks[b];x.state='live';x.refs+=1
        t=T(b,h,F.act,pay,origin,role,bound);self.t[tid]=t;F.cells[c]=tid
        self.expected[h]=E(v,pay,origin,role,bound)
        self.check('install-ticket')
        if new:
            for q in self.slots(b):
                x.owned+=1;self.pending_add[q]+=1;self.check('slot-published')
                self.blocks[q].refs+=1;self.pending_add[q]-=1;self.check('slot-acquired')
        return t
    def drop(self,b):
        x=self.blocks[b];x.refs-=1;self.pending_drop[b]-=1;self.check('owner-decrement')
        if x.refs:return
        x.state='dying';self.check('dying')
        # Explicit backwards cursor, not native RT's forward order; lifetime lemma only.
        while x.owned:
            q=self.slots(b)[x.owned-1];x.owned-=1;self.pending_drop[q]+=1;self.check('release-edge')
            self.drop(q)
        del self.names[x.name];del self.blocks[b];self.check('free-block')
    def release(self,F,c,cleanup=False):
        if c not in F.cells:assert cleanup;self.check('cleanup-empty');return
        h=self.holder(F,c);tid=F.cells.pop(c);t=self.t.pop(tid);del self.expected[h];self.pending_drop[t.b]+=1
        self.check('retire-ticket');self.drop(t.b)
    def move(self,F,c,G,d,kind='bind',paid=None):
        h=self.holder(F,c);to=self.holder(G,d) if G else (-1,0)
        tid=F.cells[c];t=self.t[tid];new=t
        if G:
            assert d not in G.cells;G.cells[d]=tid
        else:
            assert self.result is None;self.result=tid
        self.alias[to]=tid;self.check('move-copy')
        # Transfer owner atomically for shadow/holder update; source bytes clear next.
        del self.alias[to];self.alias[h]=tid
        oldE=self.expected.pop(h);t.holder=to;t.act=G.act if G else 0
        if kind=='bind':t.role='let';t.bound=self.prefix
        if kind=='return':t.paid=paid;t.origin=();t.role='temp';t.assigned=False;t.bound=0;t.payer=0
        if kind=='jump':t.payer=F.act;t.act=self.activation;t.role='param'
        # Role expectation is derived from the move contract, not an opaque copying of raw holder.
        ex=oldE
        if kind=='bind':ex=E(oldE.v,oldE.paid,oldE.origin,'let',self.prefix,oldE.payer,oldE.assigned)
        if kind=='return':
            assert not oldE.assigned
            ex=E(oldE.v,paid,(),'temp',0,0,False)
        if kind=='jump':ex=E(oldE.v,oldE.paid,oldE.origin,'param',oldE.bound,F.act,True)
        self.expected[to]=ex
        self.check('move-owner')
        del F.cells[c];del self.alias[h];self.check('move-clear')
    def stop_now(self,n,v,stage):
        self.stop=(stage,n.s,v,stage);self.controlled=stage in ('before','hold','guard')
        for q in reversed(self.subjects):self.emit('analysis-cut',q,self.stop)
        self.check('stop');raise Cut
    def pay(self,F,n,cs=(),d=None,base=None,call=False,tail=False):
        self.visits[n.s]+=1;v=self.visits[n.s];act=0 if n.op=='entry' else F.act
        ts=[self.get(F,c) for c in cs];vs=tuple(self.value(t.b) for t in ts);quote=qop(n.op,vs,n.x)
        self.check('reach')
        stage='commit'
        if self.p.cut==(n.s,v,'before'):stage='before'
        else:
            if call:
                st=self.sets[-1];assert st[0:2]==(F.act,n.s) and all((t.paid,True)==pos for t,pos in zip(ts,st[2]))
                assert len(set(F.cells[c] for c in cs))==len(cs) and all(not t.assigned and t.paid[-1]>0 for t in ts)
                for c,t in zip(cs,ts):
                    t.assigned=True
                    h=self.holder(F,c);e=self.expected[h]
                    self.expected[h]=E(e.v,e.paid,e.origin,e.role,e.bound,e.payer,True)
                    self.check('assign-argument')
            self.check('quote')
            if self.spent[0]+quote[0]>self.p.grant[0]:stage='work'
            elif self.spent[1]+quote[1]>self.p.grant[1]:stage='construction'
            elif self.p.cut==(n.s,v,'hold'):stage='hold'
            elif call and not tail and F.level==64:stage='guard'
        self.check('check')
        if stage!='commit':
            self.emit('event',act,n.s,v,n.op,tuple((self.value(t.b),t.paid,t.origin) for t in ts),None if stage=='before' else quote,stage,None,tuple(self.spent),self.prefix);self.stop_now(n,v,stage)
        self.check('hold')
        if n.op not in ('entry','local','lit','call'):
            base=result(n.op,vs,n.x,'f'+str(self.formed+1),self.p.pool)
            if base.name=='f'+str(self.formed+1):
                self.newblock(base);self.formed+=1
        if call or n.op=='entry':self.activation+=1
        self.prefix+=1;self.spent[0]+=quote[0];self.spent[1]+=quote[1];self.latest=quote
        pay=(self.activation if n.op=='entry' else act,n.s,v,self.prefix)
        if n.op=='entry':F.act=self.activation;F.bound=self.prefix
        if d is not None:self.put(F,d,base,pay)
        if id(n) in self.compiled.landing:
            csit,j=self.compiled.landing[id(n)];st=next(s for s in reversed(self.sets) if s[:2]==(F.act,csit));st[2][j]=(pay,False);self.check('producer-provisional')
        if (n.s,v)==self.p.sample:self.sample=(quote,tuple(self.spent))
        self.check('commit-pending')
        self.emit('event',act,n.s,v,n.op,tuple((self.value(t.b),t.paid,t.origin) for t in ts),quote,'commit',base,tuple(self.spent),self.prefix)
        if self.p.cut==(n.s,v,'after'):self.stop_now(n,v,'after')
        return pay
    def frame(self,name,act,origin,depth):
        f=Frame(self.next_frame,name,act,depth,self.prefix,origin);self.next_frame+=1;self.frames.append(f);self.check('new-frame');return f
    def ordinary(self,F,n,cs,d,pay):
        passids=[F.cells[c] for c in cs]
        for j,tid in enumerate(passids):assert tid in self.t;self.check('pass-copy')
        for c,tid in zip(cs,passids):
            h=self.holder(F,c);del F.cells[c];self.transit[tid]=h;self.check('pass-clear')
        G=self.frame(n.x,self.activation,pay,F.level+1)
        for j,tid in enumerate(passids):
            t=self.t[tid];old=self.transit[tid];oldE=self.expected[old]
            G.cells[j]=tid;self.alias[(G.i,j)]=tid;self.check('receive-copy')
            del self.alias[(G.i,j)];del self.transit[tid];del self.expected[old]
            t.holder=(G.i,j);t.payer=t.act;t.act=G.act;t.role='param'
            self.expected[(G.i,j)]=E(oldE.v,oldE.paid,oldE.origin,'param',oldE.bound,F.act,True)
            self.check('receive-adopt')
        self.sets.pop();self.check('close-set')
        ret=self.body(G)
        self.move(G,ret,F,d,'return',pay)
        for c in list(G.cells):self.release(G,c)
        self.frames.pop();self.check('return-frame')
    def tail(self,F,cs,rel):
        for c in rel:self.release(F,c)
        assert set(F.cells)==set(cs) and not set(cs)&set(range(len(cs)))
        self.mix[F.i]=self.activation
        for j,c in enumerate(cs):self.move(F,c,F,j,'jump')
        self.sets.pop();F.act=self.activation;F.bound=self.prefix;del self.mix[F.i];self.check('jump-adopt')
        raise Tail(())
    def execute(self,F,code):
        for ins in code:
            t,*a=ins;self.check('before-'+t)
            if t=='ret':return a[0]
            if t=='release':self.release(F,a[0])
            elif t=='lit':n,d=a;self.pay(F,n,d=d,base=self.p.pool[n.x])
            elif t=='read':n,c,d=a;self.pay(F,n,d=d,base=self.value(self.get(F,c).b))
            elif t=='op':n,cs,d=a;self.pay(F,n,cs,d)
            elif t=='bind':
                n,c,d=a;t0=self.get(F,c)
                self.emit('bind',F.act,n.s,self.value(t0.b),t0.paid,self.prefix);self.move(F,c,F,d)
            elif t=='open':
                n=a[0];self.sets.append((F.act,n.s,[None]*len(n.a)));self.check('open-set')
            elif t=='land':
                n,j,c=a;assert self.sets[-1][:2]==(F.act,n.s)
                pay=self.get(F,c).paid;assert self.sets[-1][2][j]==(pay,False)
                self.sets[-1][2][j]=(pay,True);self.check('producer-position')
            elif t=='call':
                n,cs,d,tail,rel=a;pay=self.pay(F,n,cs,call=True,tail=tail)
                if tail:self.tail(F,cs,rel)
                else:self.ordinary(F,n,cs,d,pay)
            elif t=='enter':
                n=a[0];self.visits[n.s]+=1;q=(F.act,n.s,self.visits[n.s],self.prefix);self.emit('enter',q);self.subjects.append(q);self.check('open-subject')
            elif t=='select':
                n,c,d,arms,otherwise=a;subject=self.get(F,c);v=self.value(subject.b);q=self.subjects[-1]
                choice,alts,other=n.x;assert q[1]==n.s
                if v.kind=='case' and v.data[0]==choice:
                    k=next((i for i,(tag,_) in enumerate(alts) if tag==v.data[1]),len(alts))
                    if k<len(alts):
                        b,z=arms[k];child=v.data[2];self.emit('select',q,k,v,child);self.subjects.pop()
                        self.put(F,b,child,(),subject.paid,'branch',self.prefix);self.release(F,c);self.execute(F,z)
                    else:
                        assert other;self.emit('select',q,k,v,None);self.subjects.pop();self.release(F,c);self.execute(F,otherwise)
                else:
                    none=self.p.pool['none'];self.emit('select',q,len(alts)+int(other),v,none);self.subjects.pop()
                    self.put(F,d,none,subject.paid,('none',*q));self.release(F,c)
            else:raise ValueError(ins)
            self.check('after-'+t)
    def body(self,F):
        while True:
            try:return self.execute(F,self.compiled.code[F.definition][2])
            except Tail:continue
    def run(self):
        F=self.frame('d',0,(),1)
        try:
            self.pay(F,N('entry','entry'),d=0,base=self.p.pool['input'])
            c=self.body(F);v=self.value(self.get(F,c).b)
            self.move(F,c,None,0,'project')
            for c in list(F.cells):self.release(F,c)
            self.emit('projection','value',v,tuple(self.spent),self.sample)
            tid=self.result;t=self.t.pop(tid);self.result=None;del self.expected[(-1,0)];self.pending_drop[t.b]+=1;self.check('projection-retire');self.drop(t.b)
        except Cut:
            # A semantic cut never in pass/jump: all remaining holders owned by frames.
            assert not self.transit and not self.alias and not self.mix
            for f in self.frames[::-1]:
                for c in list(f.cells):self.release(f,c,True)
                while self.sets and self.sets[-1][0]==f.act:self.sets.pop();self.check('abandon-set')
            self.emit('projection','stop',self.stop,tuple(self.spent),self.sample)
        self.frames.clear();self.subjects.clear();self.check('end-pre')
        assert not self.t and not self.expected and not self.sets and self.result is None and self.trace==self.reftrace
        # Close pool in reverse registration order; each drops exactly its owner.
        for b in reversed(list(self.blocks)):
            if b not in self.blocks:continue
            x=self.blocks[b]
            if x.pool:x.pool=False;self.pending_drop[b]+=1;self.check('pool-owner-drop');self.drop(b)
        assert not self.blocks;self.check('end')
        return self.checks,self.phases

def program(i):
    # 1,000 distinct source programs by literal and site tags. Templates cover all requested operations.
    seq=iter(range(1000))
    def n(op,*a,x=None,s=None):return N(s or f'p{i}-{next(seq)}',op,a,x)
    def lit(x):return n('lit',x=x)
    def loc(x):return n('local',x=x)
    e=V('empty','tuple',());none=V('none','case',('option',0,e))
    pool={'empty':e,'none':none,'input':V('input','nat',i%4+2),'zero':V('zero','nat',0),'one':V('one','nat',1),'k':V('k','nat',i+10)}
    variant=i%16
    g=n('let',n('add',loc('a'),lit('k')),n('tuple',loc('z'),loc('b')),x='z')
    if variant==0:body=n('add',loc('p'),lit('k'),s='root')
    elif variant==1:body=n('sub',lit('k'),loc('p'),s='root')
    elif variant==2:body=n('let',n('tuple',loc('p'),lit('k')),n('get',loc('x'),lit('one'),s='root'),x='x')
    elif variant==3:body=n('length',n('tuple',lit('k'),loc('p')),s='root')
    elif variant==4:body=n('analysis',n('case',lit('k'),x=('a',1)),loc('z'),lit('zero'),x=('a',((1,'z'),),True),s='root')
    elif variant==5:body=n('analysis',loc('p'),lit('k'),lit('zero'),x=('a',((0,'z'),(1,'y')),False),s='root')
    elif variant==6:body=n('call',loc('p'),lit('k'),x='g',s='root')
    elif variant==7:body=n('get',n('call',loc('p'),lit('k'),x='g'),lit('zero'),s='root')
    elif variant==8:body=n('call',loc('p'),lit('zero'),x='loop',s='root')
    elif variant==9:body=n('analysis',n('compare',loc('p'),lit('k')),lit('one'),lit('zero'),x=('order',((2,'z'),),True),s='root')
    elif variant==10:body=n('add',n('tuple',lit('k')),loc('p'),s='root')
    elif variant==11:body=n('get',n('tuple',loc('p')),lit('k'),s='root')
    elif variant==12:body=n('call',n('analysis',loc('p'),lit('k'),lit('zero'),x=('a',((0,'z'),(1,'y')),False)),lit('one'),x='g',s='root')
    elif variant==13:
        shared=loc('p');body=n('add',shared,shared,s='root')
    elif variant==14:body=n('call',n('analysis',n('case',lit('k'),x=('a',1)),loc('z'),lit('zero'),x=('a',((1,'z'),),True)),lit('one'),x='g',s='root')
    else:
        body=n('call',loc('p'),lit('one'),x='g',s='root');g=n('tuple',n('call',loc('a'),loc('b'),x='g'))
    loop=n('analysis',n('compare',loc('a'),lit('zero')),n('call',n('sub',loc('a'),lit('one')),n('add',loc('b'),lit('one')),x='loop'),loc('b'),x=('order',((2,'z'),),True))
    cut=None;grant=(100000,100000)
    mode=(i//16)%10
    if mode==1:grant=(i%8,100000)
    if mode==2:grant=(100000,i%3)
    if mode==3:cut=('entry',1,'before')
    if mode==4:cut=('root',1,'hold') if variant not in (4,5,9) else None
    if mode==5:cut=('root',1,'after') if variant not in (4,5,9) else None
    if mode==6:cut=('entry',1,'after')
    sample=(shared.s,2) if variant==13 else ('root',1)
    if mode==9:sample=('root',2)
    return Program({'d':(('p',),body),'g':(('a','b'),g),'loop':(('a','b'),loop)},pool,grant,cut,sample)
def main(limit=1000):
    totals=collections.Counter();ends=collections.Counter();causes=collections.Counter();h=hashlib.sha256();maxchecks=0
    for i in range(limit):
        p=program(i);tr=Ref(p).run();m=Machine(p,tr,Compiler(p));checks,ph=m.run()
        totals.update(ph);ends[tr[-1][1]]+=1;maxchecks=max(maxchecks,checks)
        if tr[-1][1]=='stop':causes[tr[-1][2][0]]+=1
        h.update(json.dumps([i,checks,tr[-1][1],sorted(ph.items())],separators=(',',':')).encode()+b'\n')
    print(json.dumps({'programs':limit,'checks':sum(totals.values()),'max_checks':maxchecks,'phase_counts':dict(sorted(totals.items())),'endings':dict(ends),'stop_causes':dict(causes),'summary_sha256':h.hexdigest()},indent=2))
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 1000)
