"""0310 exact canonical fractions: candidate E3 graph using bound 0303 integer helpers."""
import integer_base as ib
from dataclasses import dataclass
from collections import Counter
import json
from pathlib import Path
D=Path(__file__).resolve().parent
V,L,C,T,K,A,S,G,B,Q,M,P,N,O,eq,gt,lt = (getattr(ib,n) for n in ('V','L','C','T','K','A','S','G','B','Q','M','P','N','O','eq','gt','lt'))
Z=L(0);I=L(1);E=L('empty');Case=ib.Case;z=ib.z;unz=ib.unz;bt=ib.bt;h=ib.h
defs={k:v for k,v in ib.defs.items() if k!='main'}
rules={k:v for k,v in ib.rules.items()}
def F(d,ps,body):defs[d]=(ps.split(),body)
def Qok(x):return K('qout',0,x)
def Qerr(i):return K('qout',i,E)
def isyes(v,yes,no):return eq(v,I,yes,no)
def natcmp(a,b):return ('prim','compare',a,b)
def length(a):return ('length',a)
def qn(a):return G(a,0)
def qd(a):return G(a,1)
a,b,c,d,x,y,n,k,r,u,v = map(V,('a','b','c','d','x','y','n','k','r','u','v'))
# First-match shape guards handle an outside Compare as option.none, with fallback.
rules['q_order_eq']=(['a'],[
    ([['con','order',1,[]]],I,[]),([['var','x']],Z,['x'])])
F('q_nat_eq','a b',C('q_order_eq',natcmp(a,b)))
F('q_isnat','a',C('q_nat_eq',a,a))
rules['q_isint']=(['a'],[
    ([['con','zrow',0,[['var','x']]]],C('q_isnat',x),['x']),
    ([['con','zrow',1,[['var','x']]]],C('q_isnat',x),['x']),
    ([['var','x']],Z,['x'])])
# Remainder by doubling; no quotient constructed.
F('q_rem','n d',gt(d,n,n,B('r',C('q_rem',n,A(d,d)),gt(d,r,r,S(r,d)))))
F('q_gcd','a b',eq(b,Z,a,C('q_gcd',b,C('q_rem',a,b))))
F('q_quot','n d',G(C('ladder',n,d,I),0))
# raw shape, checked payloads, positive denominator. Codes 0 raw valid,1 zero denom,2 invalid.
F('q_rawstatus','a',isyes(C('q_nat_eq',length(a),L(2)),
    B('n',qn(a),B('d',qd(a),isyes(C('q_isint',n),isyes(C('q_isnat',d),eq(d,Z,I,Z),L(2)),L(2)))),L(2)))
F('q_status','a',B('s',C('q_rawstatus',a),eq(V('s'),Z,eq(C('q_gcd',C('size',qn(a)),qd(a)),I,Z,L(2)),V('s'))))
F('q_err','s',eq(V('s'),I,Qerr(1),Qerr(2)))
F('q_magpack','n x',M(n,P(x),'u',C('packneg',x),'u'))
F('q_red','n d',B('x',C('size',n),eq(x,Z,T(n,I),eq(d,I,T(n,d),
    B('g',C('q_gcd',x,d),eq(V('g'),I,T(n,d),T(C('q_magpack',n,C('q_quot',x,V('g'))),C('q_quot',d,V('g')))))))))
F('q_normal','a',C('q_red',qn(a),qd(a)))
F('q_fromint','a',isyes(C('q_isint',a),Qok(T(a,I)),Qerr(2)))
F('q_read','a',B('s',C('q_rawstatus',a),eq(V('s'),Z,Qok(C('q_normal',a)),C('q_err',V('s')))))
# Raw addition/subtraction. Distinct performed reads, same cross-pair formula.
def raw_cross(op):
    return B('n',qn(a),B('d',qd(a),B('x',qn(b),B('y',qd(b),T(C(op,C('mul',n,C('fromnat',y)),C('mul',x,C('fromnat',d))),C('nmul',d,y))))))
F('q_rawadd','a b',raw_cross('add'))
F('q_rawsub','a b',raw_cross('sub'))
F('q_rawmul','a b',T(C('mul',qn(a),qn(b)),C('nmul',qd(a),qd(b))))
F('q_addcore','a b',C('q_normal',C('q_rawadd',a,b)))
F('q_subcore','a b',C('q_normal',C('q_rawsub',a,b)))
F('q_mulcore','a b',C('q_normal',C('q_rawmul',a,b)))
F('q_cmpcore','a b',C('cmp',C('mul',qn(a),C('fromnat',qd(b))),C('mul',qn(b),C('fromnat',qd(a)))))
F('q_eqcore','a b',C('q_order_eq',C('q_cmpcore',a,b)))
F('q_negcore','a',T(C('neg',qn(a)),qd(a)))
# Trusted reciprocal of a reduced nonzero fraction; magnitude d and original sign.
F('q_recipval','a',B('n',qn(a),B('d',qd(a),T(M(n,P(d),'u',N(S(d,I)),'u'),C('size',n)))))
F('q_invcore','a',eq(C('size',qn(a)),Z,Qerr(1),Qok(C('q_recipval',a))))
F('q_divcore','a b',eq(C('size',qn(b)),Z,Qerr(1),Qok(C('q_mulcore',a,C('q_recipval',b)))))
def unary(op,target,wrap):
    vv=C(target,a)
    F(op,'a',B('s',C('q_status',a),eq(V('s'),Z,Qok(vv) if wrap else vv,C('q_err',V('s')))))
def binary(op,target,wrap):
    vv=C(target,a,b)
    F(op,'a b',B('s',C('q_status',a),eq(V('s'),Z,B('t',C('q_status',b),eq(V('t'),Z,Qok(vv) if wrap else vv,C('q_err',V('t')))),C('q_err',V('s')))))
unary('q_neg','q_negcore',True);unary('q_inv','q_invcore',False)
for op in ('add','sub','mul','cmp'):binary('q_'+op,'q_'+op+'core',True)
binary('q_div','q_divcore',False)
# Certificate: Bezout with signed numerator, validate claimed raw carrier without gcd.
F('q_bezout','c u v',C('q_order_eq',C('cmp',C('add',C('mul',u,qn(c)),C('mul',v,C('fromnat',qd(c)))),P(I))))
def check(op,raw):
    F(op,'a b c u v',eq(C('q_status',a),Z,eq(C('q_status',b),Z,eq(C('q_rawstatus',c),Z,
      isyes(C('q_isint',u),isyes(C('q_isint',v),isyes(C('q_bezout',c,u,v),
          C('q_eqcore',C(raw,a,b),c),Z),Z),Z),Z),Z),Z))
check('q_checkadd','q_rawadd');check('q_checkmul','q_rawmul')
# Harmonic sum in ascending order, shared raw add kernel; only normalization scheduling differs.
F('q_eachwalk','k n a',eq(n,Z,a,C('q_eachwalk',A(k,I),S(n,I),C('q_addcore',a,T(P(I),k)))))
F('q_finalwalk','k n a',eq(n,Z,a,C('q_finalwalk',A(k,I),S(n,I),C('q_rawadd',a,T(P(I),k)))))
F('q_harmeach','n',isyes(C('q_isnat',n),Qok(C('q_eachwalk',I,n,T(P(Z),I))),Qerr(2)))
F('q_harmfinal','n',isyes(C('q_isnat',n),Qok(C('q_normal',C('q_finalwalk',I,n,T(P(Z),I)))),Qerr(2)))
F('q_gcdpublic','a b',isyes(C('q_isnat',a),isyes(C('q_isnat',b),C('q_gcd',a,b),Qerr(2)),Qerr(2)))
# Cramer's rule for a*x+b*y=e, c*x+d*y=f, with independent substitution of both equations in program.
e,f=V('e'),V('f')
lincheck=isyes(C('q_eqcore',C('q_addcore',C('q_mulcore',a,x),C('q_mulcore',b,y)),e),
    isyes(C('q_eqcore',C('q_addcore',C('q_mulcore',c,x),C('q_mulcore',d,y)),f),Qok(T(x,y,I)),Qerr(2)),Qerr(2))
liny=B('y',C('q_mulcore',C('q_subcore',C('q_mulcore',a,f),C('q_mulcore',e,c)),V('dinv')),lincheck)
linx=B('x',C('q_mulcore',C('q_subcore',C('q_mulcore',e,d),C('q_mulcore',b,f)),V('dinv')),liny)
lininv=B('dinv',C('q_recipval',V('det')),linx)
F('q_solvevalid','a b c d e f',B('det',C('q_subcore',C('q_mulcore',a,d),C('q_mulcore',b,c)),
    eq(C('size',qn(V('det'))),Z,Qerr(3),lininv)))
def allstatus(vs,final):
    for p in reversed(vs):final=B('s'+p,C('q_status',V(p)),eq(V('s'+p),Z,final,C('q_err',V('s'+p))))
    return final
F('q_solve','a b c d e f',allstatus('abcdef',C('q_solvevalid',a,b,c,d,e,f)))
ops=['fromint','read','neg','add','sub','mul','cmp','inv','div','gcd','harmeach','harmfinal','checkadd','checkmul','solve']
def dispatch(op):
    p=V('p')
    arity=1 if op in ('fromint','read','neg','inv','harmeach','harmfinal') else 5 if op in ('checkadd','checkmul') else 6 if op=='solve' else 2
    target='q_gcdpublic' if op=='gcd' else 'q_'+op
    return C(target,p) if arity==1 else C(target,*(G(p,i) for i in range(arity)))
F('main','cmd',('caseof',V('cmd'),'qcmd',[(i,'p',dispatch(op)) for i,op in enumerate(ops)]))
def compile_defs():
    program={'entry':'main','definitions':{}}
    labels={0:'zero',1:'one',2:'two',3:'three',4:'four',5:'five','empty':'empty'}
    pool={label:v if type(v)==int else ['tuple',[]] for v,label in labels.items()}
    for dn,(ps,root) in {**defs,**{name:(p,None) for name,(p,_) in rules.items()}}.items():
        sites={}
        def emit(e,scope):
            s='s'+str(len(sites));sites[s]=None;op,*a=e
            def E(z):return emit(z,scope)
            if op=='v':node=['local',scope[a[0]]]
            elif op=='l':node=['literal',labels[a[0]]]
            elif op=='call':node=['call',a[0],[E(x) for x in a[1]]]
            elif op=='tuple':node=['tuple',[E(x) for x in a[0]]]
            elif op=='case':node=['case',a[0],a[1],E(a[2])]
            elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
            elif op=='get':node=['get',E(a[0]),E(a[1])]
            elif op=='length':node=['length',E(a[0])]
            elif op=='let':
                t,i,b=a;node=['let',E(i),emit(b,{**scope,t:dn+'.'+s})]
            elif op=='caseof':
                vv,ch,arms=a;subject=E(vv);branches=[]
                for i,(j,t,bb) in enumerate(arms):
                    inner={**scope,**({t:dn+'.'+s+'.b'+str(i)} if t else {})};branches.append([j,emit(bb,inner)])
                node=['case_of',subject,ch,branches,None]
            else:raise ValueError(op)
            sites[s]=node;return s
        if root is not None:
            r=emit(root,{p:dn+'.'+p for p in ps});program['definitions'][dn]={'parameters':ps,'root':r,'sites':sites}
        else:
            rr=[]
            for i,(pat,body,vs) in enumerate(rules[dn][1]):
                body=emit(body,{v:dn+'.r'+str(i)+'.'+v for v in vs});rr.append({'patterns':pat,'body':body})
            program['definitions'][dn]={'parameters':ps,'rules':rr,'sites':sites}
    return {'program':program,'declarations':[['zrow',2],['zcmd',len(ib.ops)],['zsign',2],['qcmd',len(ops)],['qout',4]],'pool':pool,'builtin_pool':[]}
NONE=Case('option',0,())
class Meter:
    def __init__(self,doc):
        self.doc=doc;self.W=self.C=self.E=0;self.cap=180000;self.rows=Counter();self.trace=[]
    def pay(self,row,w,c):
        self.E+=1
        if self.E>self.cap:raise RuntimeError('CAP paid events')
        self.W+=w;self.C+=c;self.rows[row]+=1;self.trace.append((row,w,c))
    def run(self,op,payload):
        self.pay('entry',1,0);return self.call('main',[Case('qcmd',ops.index(op),payload)])
    def call(self,d,args):
        f=self.doc['program']['definitions'][d]
        if 'root' in f:return self.eval(d,f['root'],dict(zip((d+'.'+p for p in f['parameters']),args,strict=True)))
        for i,rule in enumerate(f['rules']):
            env={}
            def match(p,v):
                if p[0]=='var':env[d+'.r'+str(i)+'.'+p[1]]=v;return True
                if not isinstance(v,Case) or v.ch!=p[1] or v.j!=p[2]:return False
                return v.v==() if not p[3] else len(p[3])==1 and match(p[3][0],v.v)
            if all(match(p,v) for p,v in zip(rule['patterns'],args,strict=True)):
                return self.eval(d,rule['body'],env)
        raise AssertionError('unmatched')
    def eval(self,d,s,env):
        op,*a=self.doc['program']['definitions'][d]['sites'][s]
        def E(c):return self.eval(d,c,env)
        if op=='local':self.pay(op,1,0);return env[a[0]]
        if op=='literal':
            self.pay(op,1,0);p=self.doc['pool'][a[0]];return () if p==['tuple',[]] else p
        if op=='let':v=E(a[0]);return self.eval(d,a[1],{**env,d+'.'+s:v})
        if op=='call':xs=[E(c) for c in a[1]];self.pay(op,1,0);return self.call(a[0],xs)
        if op=='tuple':
            v=tuple(E(c) for c in a[0]);j=len(v);self.pay(op,sum(map(h,v))+j+1,j+1);return v
        if op=='case':v=E(a[2]);self.pay(op,h(v)+2,2);return Case(a[0],a[1],v)
        if op=='case_of':
            v=E(a[0])
            if not isinstance(v,Case) or v.ch!=a[1]:return NONE
            for i,(j,b) in enumerate(a[2]):
                if j==v.j:return self.eval(d,b,{**env,d+'.'+s+'.b'+str(i):v.v})
            return NONE if a[3] is None else E(a[3])
        if op=='length':
            t=E(a[0])
            if type(t)==tuple:self.pay('length.tuple',1+bt(len(t)),bt(len(t)));return len(t)
            self.pay('length.wrong-kind',h(t)+1,0);return NONE
        if op=='get':
            t,i=E(a[0]),E(a[1])
            if type(t)==tuple and type(i)==int and i<len(t):self.pay('get.inside',2+bt(i),0);return t[i]
            self.pay('get.outside' if type(t)==tuple and type(i)==int else 'get.wrong-kind',h(t)+h(i)+1,0);return NONE
        if op=='prim':
            x,y=(E(c) for c in a[1]);pname=a[0]
            if type(x)!=int or type(y)!=int:self.pay(pname+'.wrong-kind',h(x)+h(y)+1,0);return NONE
            w,b=bt(x),bt(y);m=max(w,b);p=bt(2*(w+b+2))
            if pname=='add':v=x+y;self.pay('add.natural',w+b+3*(m+1)+4*p,bt(v));return v
            if pname=='sub':v=max(x-y,0);self.pay('sub.natural',w+b+w+4*p+2*(m+1),bt(v));return v
            assert pname=='compare';self.pay('compare.same-width' if w==b else 'compare.different-width',w+b+4+4*p+(2*m if w==b else 0),2)
            return Case('order',0 if x<y else 2 if x>y else 1,())
        raise ValueError(op)
def pack(v):
    if type(v)==int:return v
    if isinstance(v,Case):return ['case',v.ch,v.j,pack(v.v)]
    assert type(v)==tuple;return ['tuple',*[pack(x) for x in v]]
def unpack(v):
    if type(v)==int:return v
    if v[0]=='case':return Case(v[1],v[2],unpack(v[3]))
    assert v[0]=='tuple';return tuple(unpack(x) for x in v[1:])
def display(v):
    if type(v)==int:return str(v)
    if isinstance(v,Case):return f'{v.ch}.{v.j}('+display(v.v)+')'
    return '⟨'+','.join(map(display,v))+'⟩'
def make_start(doc,op,payload,W,C,key):
    v=Case('qcmd',ops.index(op),payload);pool=doc['pool'].copy()
    by={v:k for k,v in pool.items() if type(v)==int};by[()]='empty'
    counts=dict(doc['declarations']);counts.update(order=3,option=2,truth=2)
    def install(v):
        if v in by:return by[v]
        if type(v)==int:assert v>=0;val=v
        elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
        else:val=['tuple',[install(c) for c in v]]
        k='p'+str(len(pool));assert k not in pool;by[v]=k;pool[k]=val;return k
    label=install(v)
    return {'batch':'DOT0310','start':key,'context':{'admission':'dot0310','admission_map':'dot0310-map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'fractions','schedule':'no-external-interruption','scope':'serial-root'},
       'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':['main','entry',1],'builtin_pool':doc['builtin_pool']}
def encode(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
