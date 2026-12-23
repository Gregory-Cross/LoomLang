"""Independent graph transformation and successful-return price walker."""
import json,copy,pathlib,hashlib
from collections import Counter
from dataclasses import dataclass
P=pathlib.Path('../q0373/inputs/dot-deliveries/2026-12-23-DOT-0353-PELLS-EQUATION-WITH-EVIDENCE/PROGRAM.json')
raw=P.read_bytes();assert hashlib.sha256(raw).hexdigest()=='b211d875cdc1963e5cae8a72189c28bdf6f725e691e607c1b94986ad745f87c2'
old=json.loads(raw);new=copy.deepcopy(old)
new['program']['definitions']['mul']={'parameters':['a','b'],'root':'s0','sites':{'s0':['prim','mul',['s1','s2']],'s1':['local','mul.a'],'s2':['local','mul.b']}}
for name in old['program']['definitions']:
 if name!='mul':assert old['program']['definitions'][name]==new['program']['definitions'][name]
assert old['pool']==new['pool'] and old['declarations']==new['declarations']
@dataclass(frozen=True)
class Tag:
    choice:str
    alternative:int
    payload:object=()
def b(x):return max(1,x.bit_length())
def h(x):return b(x) if type(x)==int else 1
def sumvec(v):return tuple(sum(x[i] for x in v) for i in range(3))
def mul_price(x,y):
    a,c=b(x),b(y);r=a+c;p=b(2*(r+2));g=2*(a*c+r)
    return (a+c+r+8*p+g,b(x*y))
class Walk:
    def __init__(self,doc):self.doc=doc;self.events=[];self.products=[];self.depth=0
    def invoice(self,row,w,c):self.events.append((row,w,c))
    def cost(self,k):return (len(self.events)-k,sum(w for r,w,c in self.events[k:]),sum(c for r,w,c in self.events[k:]))
    def enter(self,d,args):
        lo=len(self.events)
        f=self.doc['program']['definitions'][d]
        if 'root' in f:v=self.expr(d,f['root'],dict((d+'.'+p,x) for p,x in zip(f['parameters'],args)))
        else:
            for i,rule in enumerate(f['rules']):
                env={}
                def match(q,x):
                    if q[0]=='var':env[f'{d}.r{i}.{q[1]}']=x;return True
                    return isinstance(x,Tag) and (x.choice,x.alternative)==tuple(q[1:3]) and (match(q[3][0],x.payload) if q[3] else x.payload==())
                if all(match(q,x) for q,x in zip(rule['patterns'],args)):
                    v=self.expr(d,rule['body'],env);break
            else:raise AssertionError('not a successful ruled call')
        if d=='mul':self.products.append((args,v,self.cost(lo)))
        return v
    def expr(self,d,s,env):
        n=self.doc['program']['definitions'][d]['sites'][s];k=n[0]
        def ev(x):return self.expr(d,x,env)
        q=self.invoice
        if k=='local':q(k,1,0);return env[n[1]]
        if k=='literal':
            q(k,1,0);v=self.doc['pool'][n[1]];return () if v==['tuple',[]] else v
        if k=='let':
            v=ev(n[1]);return self.expr(d,n[2],dict(env,**{d+'.'+s:v}))
        if k=='call':
            args=[ev(x) for x in n[2]];q(k,1,0);return self.enter(n[1],args)
        if k=='case_of':
            v=ev(n[1]);assert isinstance(v,Tag) and v.choice==n[2]
            for i,(j,t) in enumerate(n[3]):
                if j==v.alternative:return self.expr(d,t,dict(env,**{d+'.'+s+'.b'+str(i):v.payload}))
            assert False
        if k=='case':
            v=ev(n[3]);q(k,h(v)+2,2);return Tag(n[1],n[2],v)
        if k=='tuple':
            v=tuple(ev(x) for x in n[1]);q(k,sum(map(h,v))+len(v)+1,len(v)+1);return v
        if k=='get':
            t,i=ev(n[1]),ev(n[2]);assert type(t)==tuple and 0<=i<len(t);q(k,2+b(i),0);return t[i]
        if k=='length':
            v=ev(n[1]);assert type(v)==tuple;q(k,1+b(len(v)),b(len(v)));return len(v)
        if k=='prim':
            x,y=map(ev,n[2]);assert type(x)==int and type(y)==int;op=n[1]
            a,c=b(x),b(y);m=max(a,c);p=b(2*(a+c+2))
            if op=='mul':
                q(op,*mul_price(x,y));return x*y
            if op=='add':
                v=x+y;q(op,a+c+3*(m+1)+4*p,b(v));return v
            if op=='sub':
                v=max(x-y,0);q(op,a+c+a+4*p+2*(m+1),b(v));return v
            assert op=='compare';q(op,a+c+4+4*p+(2*m if a==c else 0),2);return Tag('order',0 if x<y else 1 if x==y else 2)
        raise ValueError(n)
v=(13,649,180,0,3,((3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6)))
runs=[]
for name,doc in [('old',old),('new',new)]:
    w=Walk(doc);w.invoice('entry',1,0);r=w.enter('main',[v]);assert r==Tag('pell',0)
    x=w.cost(0);products=sumvec([t[2] for t in w.products]);outside=tuple(a-b for a,b in zip(x,products))
    print(name,'total E,W,C',x,'products',len(w.products),products,'outside product bodies',outside)
    runs.append((w,x,products,outside))
assert runs[0][3]==runs[1][3] and len(runs[0][0].products)==len(runs[1][0].products)
for a,c in zip(runs[0][0].products,runs[1][0].products):
    assert a[:2]==c[:2];print('product',a[0],a[1],'old',a[2],'new',c[2])
print('delta new-old',tuple(a-b for a,b in zip(runs[1][1],runs[0][1])))
for pair in [(0,0),(0,3),(3,0),(3,4),(18,18)]:
    print('helper body',pair,end=' ')
    for doc in (old,new):
        w=Walk(doc);r=w.enter('mul',list(pair));assert r==pair[0]*pair[1];print(w.cost(0),end=' ')
    print()
def start(doc,profile):
    pool=copy.deepcopy(doc['pool']);by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
    def install(x):
        if x in by:return by[x]
        val=x if type(x)==int else ['tuple',[install(y) for y in x]]
        k='p'+str(len(pool));by[x]=k;pool[k]=val;return k
    root=install(v)
    return {'batch':'DOT0373READER','start':profile,'context':{'admission':'reader','admission_map':'reader-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'pell-certificate','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':1000000,'C':1000000},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
def save(path,obj):pathlib.Path(path).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
save('PROGRAM-E4.json',new);save('OLD-START.json',start(old,'a3b-pair'));save('NEW-START.json',start(new,'a4-pair'))
