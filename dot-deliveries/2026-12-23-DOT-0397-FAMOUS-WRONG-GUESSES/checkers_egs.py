"""Eight E3 checker graph generators. Exact prior helper graphs; no host-derived verdicts injected."""
from pathlib import Path
import copy,json
from prior_model import PriceModel,Case,Cut
D=Path(__file__).parent
BASE=json.loads((D/'NAT-HELPERS.json').read_text())
def V(x):return ('v',x)
def L(x):return ('l',x)
def C(f,*xs):return ('call',f,xs)
def P(k,a,b):return ('prim',k,a,b)
def A(a,b):return P('add',a,b)
def S(a,b):return P('sub',a,b)
def M(a,b):return C('nmul',a,b)
def G(x,i):return ('get',x,L(i)if type(i)is int else i)
def Len(x):return ('length',x)
def B(x,a,b):return ('let',x,a,b)
def Q(a,b,l,e,g):return B('__qa',a,B('__qb',b,('caseof',P('compare',V('__qa'),V('__qb')),'order',[(0,None,l),(1,None,e),(2,None,g)])))
Z,O,T=L(0),L(1),L(2)
def eq(a,b):return Q(a,b,Z,O,Z)
def lt(a,b):return Q(a,b,O,Z,Z)
def gt(a,b):return Q(a,b,Z,Z,O)
def le(a,b):return Q(a,b,O,O,Z)
def IF(c,yes,no=Z):return Q(c,Z,no,no,yes)
def AND(*tests):
    x=O
    for t in reversed(tests):x=IF(t,x,Z)
    return x
def OR(*tests):
    x=Z
    for t in reversed(tests):x=IF(t,O,x)
    return x
def guard(tests,body,no=Z):
    for t in reversed(tests):body=IF(t,body,no)
    return body
def fields(p,names,body,start=0):
    for i,k in reversed(list(enumerate(names,start))):body=B(k,G(p,i),body)
    return body
def valid(p,body,arity=None,minlen=None):
    length=V('length0')
    tests=[C('isnat',length)]
    if arity is not None:tests+=[eq(length,L(arity))]
    if minlen is not None:tests+=[le(L(minlen),length)]
    return B('length0',Len(p),guard(tests+[C('allnat',p,Z,length)],body))
def verdict(b):return IF(b,T,O)
def defs_for(kind):
    f={}
    def F(n,ps,body):f[n]=(ps.split(),body)
    a,b,c,d,p,n,i,j,k,r,s,x,y,z,l,v,q,w,h,lo,hi,total,prev=map(V,'a b c d p n i j k r s x y z l v q w h lo hi total prev'.split())
    F('isnat','x',C('classnat',P('compare',x,x)))
    F('allnat','p i l',IF(eq(i,l),O,IF(C('isnat',G(p,i)),C('allnat',p,A(i,O),l),Z)))
    F('powtwo','n',IF(eq(n,Z),O,B('v',C('powtwo',S(n,O)),A(v,v))))
    F('proper','a b n',AND(gt(a,O),gt(b,O),eq(M(a,b),n)))
    F('odd','n',eq(C('frac_rem',n,T),O))
    if kind=='fermat':
        body=fields(p,['n','a','b'],verdict(C('proper',a,b,A(C('powtwo',C('powtwo',n)),O))))
        F('main','p',valid(p,body,3))
    elif kind=='mersenne':
        approved=OR(*(eq(n,L(k)) for k in (2,3,5,7,13,17,19,31,67,127,257)))
        F('main','p',valid(p,fields(p,['n','a','b'],guard([approved],verdict(C('proper',a,b,S(C('powtwo',n),O))))),3))
    elif kind=='euler5':
        F('powfive','x',B('y',M(x,x),M(M(y,y),x)))
        F('main','p',valid(p,fields(p,['a','b','c','d','x'],guard([gt(a,Z),gt(b,Z),gt(c,Z),gt(d,Z),gt(x,Z)],verdict(eq(A(A(C('powfive',a),C('powfive',b)),A(C('powfive',c),C('powfive',d))),C('powfive',x))))),5))
    elif kind in ('goldbach','polignac'):
        # n, then proper factors for each candidate p. n tested odd. Index i is square root or exponent count.
        # s=2*i*i in Goldbach, or 2^i in Polignac. candidate 1: Goldbach historical valid representation;
        # Polignac no odd prime there, special [0,0] marker accepted, then advance.
        nxt=A(s,A(A(A(i,i),A(i,i)),T)) if kind=='goldbach' else A(s,s)
        advance=C('walk',p,n,A(i,O),nxt,A(j,T),l)
        good=IF(eq(v,O),O if kind=='goldbach' else IF(AND(eq(a,Z),eq(b,Z)),advance,O),
                IF(C('proper',a,b,v),advance,O))
        F('walk','p n i s j l',IF(gt(s,n),IF(eq(j,l),T,O),
          IF(eq(s,n),IF(eq(j,l),T,O),IF(lt(A(j,O),l),
             B('a',G(p,j),B('b',G(p,A(j,O)),B('v',S(n,s),good))),O))))
        F('main','p',valid(p,B('n',G(p,0),guard([gt(n,L(0 if kind=='goldbach' else 3)),C('odd',n)],
          C('walk',p,n,Z if kind=='goldbach' else O,Z if kind=='goldbach' else T,O,Len(p)))),minlen=1))
    elif kind=='egs':
        # [2,D,a0,q0,...,a9,q9], D>0, Q positive and a_i q_i=D, sorted denominators.
        # Equal denominators imply equal validated q. Enumerate multiplicity per maximal equal block.
        F('groupend','p i a',IF(eq(i,L(22)),i,IF(eq(G(p,i),a),C('groupend',p,A(i,T),a),i)))
        F('choices','p j k w total lo hi',IF(gt(total,hi),Z,
          IF(C('subs',p,j,total,lo,hi),O,IF(eq(k,j),Z,C('choices',p,j,A(k,T),w,A(total,w),lo,hi)))))
        F('subs','p i total lo hi',IF(gt(total,hi),Z,IF(eq(i,L(22)),le(lo,total),
            B('j',C('groupend',p,i,G(p,i)),C('choices',p,j,i,G(p,A(i,O)),total,lo,hi)))))
        F('weights','p i prev total d',IF(eq(i,L(22)),
          IF(lt(M(L(30),total),M(L(59),d)),IF(C('subs',p,T,Z,S(total,d),d),O,T),Z),
          B('a',G(p,i),B('b',G(p,A(i,O)),guard([gt(a,Z),gt(b,Z),le(prev,a),eq(M(a,b),d)],
            C('weights',p,A(i,T),a,A(total,b),d))))))
        F('main','p',valid(p,fields(p,['n','d'],guard([eq(n,T),gt(d,Z)],C('weights',p,T,Z,Z,d))),22))
    elif kind=='latin':
        # n=10, then interleaved A,B cells row-major. pair scan using row/column counters.
        # i/j denotes flat cell coordinate. r,c are row,col first cell, x,y second. a,b first square pair.
        J=A(A(j,j),O)
        advance=C('paircheck',p,A(j,O),r,c,IF(eq(y,L(9)),A(x,O),x),IF(eq(y,L(9)),Z,A(y,O)),a,b)
        same=OR(eq(r,x),eq(c,y))
        collision=IF(eq(a,G(p,J)),OR(eq(b,G(p,A(J,O))),same),AND(eq(b,G(p,A(J,O))),same))
        F('paircheck','p j r c x y a b',IF(eq(j,L(100)),O,IF(collision,Z,advance)))
        I=A(A(i,i),O)
        nextrow=IF(eq(c,L(9)),A(r,O),r);nextcol=IF(eq(c,L(9)),Z,A(c,O))
        body=guard([lt(a,L(10)),lt(b,L(10))],IF(C('paircheck',p,A(i,O),r,c,nextrow,nextcol,a,b),
            C('outer',p,A(i,O),nextrow,nextcol),O),O)
        F('outer','p i r c',IF(eq(i,L(100)),T,B('a',G(p,I),B('b',G(p,A(I,O)),body))))
        F('main','p',valid(p,guard([eq(G(p,0),L(10))],C('outer',p,Z,Z,Z)),201))
    elif kind=='polya':
        # Direct finite trial division lambda(n) sign indicator (1 positive, 0 negative).
        # count +/- separately in tail recursive sum. No memo and no hidden prime oracle.
        F('lam','n d k',IF(eq(n,O),k,IF(gt(M(d,d),n),S(O,k),
            IF(eq(C('frac_rem',n,d),Z),C('lam',C('frac_quot',n,d),d,S(O,k)),C('lam',n,A(d,O),k)))))
        F('lwalk','n i a b',IF(gt(i,n),verdict(gt(a,b)),
            IF(C('lam',i,T,O),C('lwalk',n,A(i,O),A(a,O),b),C('lwalk',n,A(i,O),a,A(b,O)))))
        F('main','p',valid(p,B('n',G(p,0),guard([gt(n,O)],C('lwalk',n,O,Z,Z))),1))
    else:raise ValueError(kind)
    return f
def program(kind,builtin=False):
    f=defs_for(kind);defs=copy.deepcopy(BASE['definitions']);pool=copy.deepcopy(BASE['pool'])
    if builtin:defs['nmul']={'parameters':['a','b'],'root':'r','sites':{'r':['prim','mul',['a','b']],'a':['local','nmul.a'],'b':['local','nmul.b']}}
    labels={v:k for k,v in pool.items() if type(v)is int}
    def label(v):
        if v not in labels:labels[v]='n'+str(v);pool[labels[v]]=v
        return labels[v]
    for dn,(ps,root) in f.items():
        sites={}
        def emit(e,scope):
            sid='s'+str(len(sites));sites[sid]=None;op,*a=e
            def E(t):return emit(t,scope)
            if op=='v':node=['local',scope[a[0]]]
            elif op=='l':node=['literal',label(a[0])]
            elif op=='call':node=['call',a[0],[E(x)for x in a[1]]]
            elif op=='get':node=['get',E(a[0]),E(a[1])]
            elif op=='length':node=['length',E(a[0])]
            elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
            elif op=='let':node=['let',E(a[1]),emit(a[2],{**scope,a[0]:dn+'.'+sid})]
            elif op=='caseof':node=['case_of',E(a[0]),a[1],[[j,emit(t,scope)]for j,_,t in a[2]],None]
            else:raise ValueError(e)
            sites[sid]=node;return sid
        rootid=emit(root,{p:dn+'.'+p for p in ps});defs[dn]={'parameters':ps,'root':rootid,'sites':sites}
    # classify a compare's result by rules. Complete order.1 means natural; fallback any other value.
    defs['classnat']={'parameters':['p'],'sites':{'yes':['literal',label(1)],'no':['literal',label(0)]},'rules':[{'patterns':[['con','order',1,[]]],'body':'yes'},{'patterns':[['var','x']],'body':'no'}]}
    # Remove unreachable library helpers and own helper graphs before E3 admission.
    seen=set();todo=['main']
    while todo:
        d=todo.pop()
        if d in seen:continue
        seen.add(d);todo.extend(s[1] for s in defs[d]['sites'].values() if s[0]=='call')
    defs={k:v for k,v in defs.items() if k in seen}
    # Preserve complete distinct catalogue; builtin empty + none.
    pool['none']=['case','option',2,0,'empty']
    return {'program':{'entry':'main','definitions':defs},'pool':pool,'builtin_pool':['empty','none'],'declarations':[]}
def start(kind,p,key,builtin=False,w=10**10,c=10**10):
    a=program(kind,builtin);pool=a['pool'];by={v:k for k,v in pool.items() if type(v)is int};by[()]= 'empty'
    def install(x):
        if type(x)is list:x=tuple(x)
        if type(x)is tuple:
            refs=[install(v)for v in x];row=['tuple',refs]
            for k,v in pool.items():
                if v==row and type(v)is list:return k
        elif type(x)is int:
            assert x>=0
            if x in by:return by[x]
            row=x
        else:raise ValueError(x)
        k='input'+str(len(pool));pool[k]=row
        if type(x)is int:by[x]=k
        return k
    root=install(p)
    return {'batch':'DOT0397','start':key,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':kind,'schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'input':root},'offered':['input'],'grant':{'W':w,'C':c},'selection':['main','entry',1],**a}
class Meter(PriceModel):
    def call(self,d,args):
        if d=='classnat':
            x=args[0];self.pay('literal',1,0);return 1 if isinstance(x,Case) and x.ch=='order' and x.j==1 and x.v==() else 0
        return super().call(d,args)
