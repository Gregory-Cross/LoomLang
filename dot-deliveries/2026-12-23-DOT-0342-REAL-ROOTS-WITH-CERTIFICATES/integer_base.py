"""Build an E3 integer library with two rows, and model the exact priced source graph."""
from dataclasses import dataclass
from collections import Counter
from pathlib import Path
import json
D=Path(__file__).resolve().parent
V=lambda x:('v',x)
L=lambda x:('l',x)
C=lambda d,*xs:('call',d,xs)
T=lambda *xs:('tuple',xs)
K=lambda ch,j,x:('case',ch,j,x)
A=lambda x,y:('prim','add',x,y)
S=lambda x,y:('prim','sub',x,y)
G=lambda x,i:('get',x,L(i))
B=lambda x,a,b:('let',x,a,b)
Q=lambda a,b,l,e,g:('caseof',('prim','compare',a,b),'order',[(0,None,l),(1,None,e),(2,None,g)])
M=lambda t,u,p,v,q:('caseof',t,'zrow',[(0,p,u),(1,q,v)])
P=lambda t:K('zrow',0,t)
N=lambda t:K('zrow',1,t)
O=lambda j:K('order',j,L('empty'))
Z=L(0);I=L(1)
def eq(a,b,y,n):return Q(a,b,n,y,n)
def gt(a,b,y,n):return Q(a,b,n,n,y)
def lt(a,b,y,n):return Q(a,b,y,n,n)
defs={}
def F(d,ps,body):defs[d]=(ps.split(),body)
def rows2(a,b,pp,pn,np,nn):
    return M(a,M(b,pp,'y',pn,'y'),'x',M(b,np,'y',nn,'y'),'x')
x,y,a,b=map(V,('x','y','a','b'))
F('fromnat','a',P(a))
F('neg','a',M(a,eq(x,Z,P(Z),N(S(x,I))),'x',P(A(x,I)),'x'))
F('size','a',M(a,x,'x',A(x,I),'x'))
F('sign','a',M(a,Z,'x',I,'x'))
F('mixed','x y',gt(x,y,P(S(S(x,y),I)),N(S(y,x))))
F('diff','x y',lt(x,y,N(S(S(y,x),I)),P(S(x,y))))
F('add','a b',rows2(a,b,P(A(x,y)),C('mixed',x,y),C('mixed',y,x),N(A(A(x,y),I))))
F('sub','a b',rows2(a,b,C('diff',x,y),P(A(A(x,y),I)),N(A(x,y)),C('diff',y,x)))
F('cmp','a b',rows2(a,b,('prim','compare',x,y),O(2),O(0),('prim','compare',y,x)))
# ladder(n,step,weight) consumes multiples of step in descending powers, returns (weighted sum,residual).
# Input steps > 0, weights natural. Repeated doubling with bounded depth, no primitive multiplication/division.
n,step,w=map(V,('n','step','w'))
F('ladder','n step w',gt(step,n,T(Z,n),B('t',C('ladder',n,A(step,step),A(w,w)),B('r',G(V('t'),1),gt(step,V('r'),V('t'),T(A(G(V('t'),0),w),S(V('r'),step)))))))
F('nmul','a b',eq(a,Z,Z,eq(b,Z,Z, G(C('ladder',b,I,a),0))))
# Multiplication of opposite rows: return zero if nonnegative factor zero, else N(product-1).
F('mulmix','x y',eq(x,Z,P(Z),N(S(C('nmul',x,A(y,I)),I))))
F('mul','a b',rows2(a,b,P(C('nmul',x,y)),C('mulmix',x,y),C('mulmix',y,x),P(C('nmul',A(x,I),A(y,I)))))
# q negative packing: the unique zero stays P(0); nonzero N(q-1).
F('packneg','q',eq(V('q'),Z,P(Z),N(S(V('q'),I))))
# Positive dividend: no remainder adjustment. Negative dividend: if remainder zero, pack sign differently;
# if nonzero, q magnitude increases by one and remainder becomes |b|-r.
q,r,d=map(V,('q','r','d'))
F('divpp','q r',T(P(q),P(r)))
F('divpn','q r',T(C('packneg',q),P(r)))
F('divnp','q r d',eq(r,Z,T(C('packneg',q),P(Z)),T(N(q),P(S(d,r)))))
F('divnn','q r d',eq(r,Z,T(P(q),P(Z)),T(P(A(q,I)),P(S(d,r)))))
# Direct dispatch by rows, each natural division shares the same ladder.
def unpackdiv(u,v,target,withd=False):
    return B('d',v,B('t',C('ladder',u,d,I),C(target,G(V('t'),0),G(V('t'),1),*([d] if withd else []))))
F('div','a b',rows2(a,b,eq(y,Z,T(P(Z),a),unpackdiv(x,y,'divpp')),
    unpackdiv(x,A(y,I),'divpn'),eq(y,Z,T(P(Z),a),unpackdiv(A(x,I),y,'divnp',True)),
    unpackdiv(A(x,I),A(y,I),'divnn',True)))
# Direct pattern-dispatched checker v2. Return natural 1/0, preserving all equality and remainder requirements.
# Body for nonnegative a, given legitimate product sign, q magnitude.
F('checkpos','a d q r',eq(q,Z,eq(a,r,I,Z),eq(q,I,eq(a,A(d,r),I,Z),eq(a,A(C('nmul',d,q),r),I,Z))))
F('checkneg','a d q r',eq(q,Z,Z,eq(q,I,eq(d,A(a,r),I,Z),eq(C('nmul',d,q),A(a,r),I,Z))))
# The four patterns uniquely bind each row payload. Final all-variable head is a refusal control.
rules={}
def check_body(s,t,u,v):
    aa,bb,qq,rr=(V(k) for k in ('x','y','z','r'))
    def nz(dexpr):
        if v:return Z
        if s==0:
            if u==t: rel=C('checkpos',aa,V('d'),qq if u==0 else A(qq,I),rr)
            elif u==0:rel=eq(qq,Z,eq(aa,rr,I,Z),Z)
            else:rel=Z
        else:
            if u!=t:rel=C('checkneg',A(aa,I),V('d'),qq if u==0 else A(qq,I),rr)
            else:rel=Z
        return B('d',dexpr,lt(rr,V('d'),rel,Z))
    if t:return nz(A(bb,I))
    zero=eq(qq,Z,eq(aa,rr,I,Z),Z) if u==0 and v==s else Z
    return eq(bb,Z,zero,nz(bb))
from itertools import product
rrules=[]
for tags in product((0,1),repeat=4):
    pat=[['con','zrow',j,[['var',p]]] for j,p in zip(tags,('x','y','z','r'))]
    rrules.append((pat,check_body(*tags),['x','y','z','r']))
rrules.append(([['var',p] for p in ('x','y','z','r')],Z,['x','y','z','r']))
rules['check']=(['a','b','q','r'],rrules)
ops=['fromnat','neg','add','sub','cmp','mul','div','size','check']
def dispatch(op):
    z=V('p')
    if op in ('fromnat','neg','size'):return C(op,z)
    return C(op,*(G(z,i) for i in range(4 if op=='check' else 2)))
F('main','cmd',('caseof',V('cmd'),'zcmd',[(i,'p',dispatch(op)) for i,op in enumerate(ops)]))
def compile_defs():
    program={'entry':'main','definitions':{}}
    pool={'zero':0,'one':1,'two':2,'three':3,'empty':['tuple',[]]}
    labels={0:'zero',1:'one',2:'two',3:'three','empty':'empty'}
    for dn,(ps,root) in {**defs,**{n:(p,None) for n,(p,_) in rules.items()}}.items():
        sites={}
        def emit(e,scope):
            s='s'+str(len(sites));sites[s]=None;op,*a=e
            def E(c):return emit(c,scope)
            if op=='v':node=['local',scope[a[0]]]
            elif op=='l':node=['literal',labels[a[0]]]
            elif op=='call':node=['call',a[0],[E(x) for x in a[1]]]
            elif op=='tuple':node=['tuple',[E(x) for x in a[0]]]
            elif op=='case':node=['case',a[0],a[1],E(a[2])]
            elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
            elif op=='get':node=['get',E(a[0]),E(a[1])]
            elif op=='let':
                t,i,b=a;node=['let',E(i),emit(b,{**scope,t:dn+'.'+s})]
            elif op=='caseof':
                v,ch,arms=a;subj=E(v);branches=[]
                for idx,(j,t,bb) in enumerate(arms):
                    inner={**scope,**({t:dn+'.'+s+'.b'+str(idx)} if t else {})}
                    branches.append([j,emit(bb,inner)])
                node=['case_of',subj,ch,branches,None]
            else:raise ValueError(op)
            sites[s]=node;return s
        if root is not None:
            r=emit(root,{p:dn+'.'+p for p in ps})
            program['definitions'][dn]={'parameters':ps,'root':r,'sites':sites}
        else:
            rr=[]
            for i,(pat,body,vs) in enumerate(rules[dn][1]):
                r=emit(body,{v:dn+'.r'+str(i)+'.'+v for v in vs})
                rr.append({'patterns':pat,'body':r})
            program['definitions'][dn]={'parameters':ps,'rules':rr,'sites':sites}
    return {'program':program,'declarations':[['zrow',2],['zcmd',len(ops)]],'pool':pool,'builtin_pool':[]}
@dataclass(frozen=True)
class Case:
    ch:str
    j:int
    v:object
def z(n):return Case('zrow',int(n<0),n if n>=0 else -n-1)
def unz(v):
    assert isinstance(v,Case) and v.ch=='zrow' and v.j in (0,1) and type(v.v)==int
    return v.v if v.j==0 else -v.v-1
def bt(n):return max(1,n.bit_length())
def h(v):return bt(v) if type(v)==int else 1
class Meter:
    def __init__(self,doc):
        self.doc=doc;self.W=self.C=self.E=0;self.rows=Counter();self.cap=120000
    def pay(self,row,w,c):
        self.E+=1
        if self.E>self.cap:raise RuntimeError('CAP paid events')
        self.W+=w;self.C+=c;self.rows[row]+=1
    def run(self,op,args):
        vv=args[0] if op=='fromnat' else z(args[0]) if op in ('neg','size') else tuple(map(z,args))
        self.pay('entry',1,0);return self.call('main',[Case('zcmd',ops.index(op),vv)])
    def call(self,d,args):
        f=self.doc['program']['definitions'][d]
        if 'root' in f:
            return self.eval(d,f['root'],dict(zip((d+'.'+p for p in f['parameters']),args,strict=True)))
        for i,rule in enumerate(f['rules']):
            env={}
            def match(p,v):
                if p[0]=='var':env[d+'.r'+str(i)+'.'+p[1]]=v;return True
                return isinstance(v,Case) and v.ch==p[1] and v.j==p[2] and len(p[3])==1 and match(p[3][0],v.v)
            if all(match(p,v) for p,v in zip(rule['patterns'],args,strict=True)):
                return self.eval(d,rule['body'],env)
        raise AssertionError('unmatched')
    def eval(self,d,s,env):
        op,*a=self.doc['program']['definitions'][d]['sites'][s]
        def E(c):return self.eval(d,c,env)
        if op=='local':self.pay(op,1,0);return env[a[0]]
        if op=='literal':
            self.pay(op,1,0)
            p=self.doc['pool'][a[0]]
            return () if p==['tuple',[]] else p
        if op=='let':
            v=E(a[0]);return self.eval(d,a[1],{**env,d+'.'+s:v})
        if op=='call':
            xs=[E(c) for c in a[1]];self.pay(op,1,0);return self.call(a[0],xs)
        if op=='tuple':
            v=tuple(E(c) for c in a[0]);j=len(v);self.pay(op,sum(map(h,v))+j+1,j+1);return v
        if op=='case':
            v=E(a[2]);self.pay(op,h(v)+2,2);return Case(a[0],a[1],v)
        if op=='case_of':
            v=E(a[0]);assert isinstance(v,Case) and v.ch==a[1]
            for i,(j,b) in enumerate(a[2]):
                if j==v.j:return self.eval(d,b,{**env,d+'.'+s+'.b'+str(i):v.v})
            raise AssertionError('outside')
        if op=='get':
            t,i=E(a[0]),E(a[1]);assert type(t)==tuple and type(i)==int and i<len(t)
            self.pay(op,2+bt(i),0);return t[i]
        if op=='prim':
            x,y=(E(c) for c in a[1]);assert type(x)==type(y)==int and min(x,y)>=0
            w,b=bt(x),bt(y);m=max(w,b);p=bt(2*(w+b+2))
            if a[0]=='add':
                v=x+y;self.pay('add',w+b+3*(m+1)+4*p,bt(v));return v
            if a[0]=='sub':
                v=max(x-y,0);self.pay('sub',w+b+w+4*p+2*(m+1),bt(v));return v
            assert a[0]=='compare'
            self.pay('compare',w+b+4+4*p+(2*m if w==b else 0),2)
            return Case('order',0 if x<y else 2 if x>y else 1,())
        raise ValueError(op)
def decode(op,v):
    if op in ('size','check'):assert type(v)==int;return v
    if op=='cmp':assert v.ch=='order';return v.j
    if op=='div':return [unz(v[0]),unz(v[1])]
    return unz(v)
def display(v):
    if type(v)==int:return str(v)
    if isinstance(v,Case):return f'{v.ch}.{v.j}('+display(v.v)+')'
    return '⟨'+','.join(map(display,v))+'⟩'
def make_start(doc,op,args,W,C,key,build='dot-linux-reference'):
    v=args[0] if op=='fromnat' else z(args[0]) if op in ('neg','size') else tuple(map(z,args))
    v=Case('zcmd',ops.index(op),v)
    pool=doc['pool'].copy()
    by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
    def install(v):
        if v in by:return by[v]
        if type(v)==int: assert v>=0; val=v
        elif isinstance(v,Case):
            cnt={'zrow':2,'zcmd':len(ops)}[v.ch]
            val=['case',v.ch,cnt,v.j,install(v.v)]
        else:val=['tuple',[install(c) for c in v]]
        k='p'+str(len(pool));assert k not in pool
        by[v]=k;pool[k]=val;return k
    label=install(v)
    return {'batch':'DOT0303','start':key,'context':{'admission':'dot0303','admission_map':'dot0303-map','build':build,'descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'integer-two-rows','schedule':'no-external-interruption','scope':'serial-root'},
            'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
def encode(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
if __name__=='__main__':
    (D/'PROGRAM.json').write_bytes(encode(compile_defs()))
