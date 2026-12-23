"""Shared helpers, no author code. Use: the tools folder (with e3.py) in LOOM_TOOLS, the author's folder as argument 1."""
import os,sys,json,itertools
from math import comb
sys.path.insert(0,os.environ['LOOM_TOOLS'])
from e3 import *
A=sys.argv[1] if len(sys.argv)>1 else '.'
def load(n): return json.load(open(os.path.join(A,n)))
FAM=[('row',0,10),('squares',1,10),('vandermonde',0,10),('alternating',0,-1),('first-moment',0,10),('second-factorial',0,10),('hockey-stick',0,-1),('partial-alternating',0,-1)]
PRICE=[('row',d,0) for d in range(4)]
def graph(f): return load('checker-%s-d%d-q%d.json'%f)
# ---- polynomials as dicts exponent -> coefficient; the eight descriptors typed by hand from MATHEMATICS.md
def plus(a,b,s=1):
    c=dict(a)
    for e,v in b.items(): c[e]=c.get(e,0)+s*v
    return {e:v for e,v in c.items() if v}
def mul(a,b):
    c={}
    for e,x in a.items():
        for f,y in b.items():
            g=tuple(map(sum,zip(e,f))); c[g]=c.get(g,0)+x*y
    return {e:v for e,v in c.items() if v}
class P:
    def __init__(s,d): s.d=d
    def __add__(s,o): return P(plus(s.d,o.d if isinstance(o,P) else s.k(o)))
    def k(s,n): return {(0,)*4:n} if n else {}
    __radd__=__add__
    def __sub__(s,o): return s+(-1)*(o if isinstance(o,P) else P(s.k(o)))
    def __rsub__(s,o): return (-1)*s+o
    def __mul__(s,o): return P(mul(s.d,o.d if isinstance(o,P) else s.k(o)))
    __rmul__=__mul__
N,K,M_,R=[P({tuple(int(i==j) for i in range(4)):1}) for j in range(4)]
def shiftk(p):       # k -> k+1
    out=P({})
    for e,v in p.d.items():
        t=P({(e[0],0,e[2],e[3]):v})
        for _ in range(e[1]): t=t*(K+1)
        out=out+t
    return out
# name: variables in the author's order, Z, A, B, delta, D, base fields, normalised
DESC={
'row':((0,1),K,N-K,K+1,2*K-N,N,(1,0),1),
'squares':((0,1),K*K,(N-K)*(N-K),(K+1)*(K+1),N*N*N-2*(2*N-1)*(N-K)*(N-K),N*N*N,(1,0),1),
'vandermonde':((0,1,2,3),K*(M_-R+K),(N-K)*(R-K),(K+1)*(M_-R+K+1),(N+M_)*K-N*R,N*(N+M_-R),(1,0),1),
'alternating':((0,1),K,-1*(N-K),K+1,N,N,(0,1),0),
'first-moment':((0,1),K-1,N-K,K,2*K-N-1,N-1,(1,0),1),
'second-factorial':((0,1),K-2,N-K,K-1,2*K-N-2,N-2,(1,0),1),
'hockey-stick':((1,3),K-R,K+1,K+1-R,R+1,R+1,(0,1),0),
'partial-alternating':((0,1),K,-1*(N-K),K+1,N,N,(0,1),0)}
SOL={'row':[-1],'squares':[0,2,-3],'vandermonde':[-1],'alternating':[-1],'first-moment':[-1],'second-factorial':[-1],'hockey-stick':[1],'partial-alternating':[-1]}
IDX={f[0]:i for i,f in enumerate(FAM)}
def monos(n,d): return sorted((e for e in itertools.product(range(d+1),repeat=n) if sum(e)<=d),key=lambda e:(sum(e),e))
def proj(p,vs):
    out={}
    for e,v in p.d.items(): assert all(e[j]==0 for j in range(4) if j not in vs); out[tuple(e[j] for j in vs)]=v
    return out
def full(e,vs):
    f=[0]*4
    for j,x in zip(vs,e): f[j]=x
    return P({tuple(f):1})
def expected(f):
    """equations that a sound graph must check: lists of (weights on signed coefficients, right side)"""
    name,d,q=f; vs,Z,A_,B_,dl,D,base,norm=DESC[name]
    den=sorted(proj(D,vs).items()); basis=monos(len(vs),d)
    cols=[proj(A_*shiftk(Z*full(e,vs))-B_*(Z*full(e,vs)),vs) for e in basis]; rhs=proj(B_*dl,vs)
    rows=[([c.get(k,0) for c in cols],rhs.get(k,0)) for k in sorted(set(rhs).union(*cols))]
    return den,basis,rows,base,norm
def valid(f):
    name,d,q=f; den,basis,rows,base,norm=expected(f); s=SOL[name]
    c=(s+[0]*len(basis))[:len(basis)]
    co=[v for _,v in den]+c+(([1]+[0]*q) if norm else [])
    return [IDX[name],*base]+[y for x in co for y in (max(x,0),max(-x,0))]
def pool(n=1100): 
    p={'n%d'%i:i for i in range(n)}; p['empty']=['tuple',[]]; p['none']=['case','option',2,0,'empty']; return p
class Walk:
    """for more than 90 nested choices, which e3.Prog cannot nest: the same priced steps, walked site by site"""
    def __init__(s,g):
        s.S=g['definitions']['main']['sites']; s.root=g['definitions']['main']['root']
        s.p=Prog({'main':{'parameters':['p'],'root':'a','sites':{'a':['local','main.p']}}},'main'); s.r=s.p.runtime()
    def run(s,v):
        S,r,m=s.S,s.r,s.p.m; m[:]=[1,0,1,None,None]; env={'p':v}
        def ev(k):
            e=S[k]; o=e[0]
            if o=='literal': return r['rd'](int(e[1][1:]))
            if o=='local': return r['rd'](env[e[1][5:]])
            if o=='length': return r['length'](ev(e[1]))
            if o=='get': a=ev(e[1]); return r['get'](a,ev(e[2]))
            a=ev(e[2][0]); return r['prim'](e[1],a,ev(e[2][1]))
        k=s.root
        while 1:
            e=S[k]
            if e[0]=='let': env[k]=ev(e[1]); k=e[2]
            elif e[0]=='case_of':
                c=ev(e[1])
                if not(type(c) is Case and c.c=='order'): return ('result',NONE,*m[:3])
                k=e[3][0][1] if c.t==1 else e[4]
            else: return ('result',ev(k),*m[:3])
def runner(g,extra=()):
    if sum(e[0]=='case_of' for e in g['definitions']['main']['sites'].values())>90: return Walk(g)
    p=Prog(g['definitions'],g['entry'])
    for d in g['definitions'].values():
        for e in d['sites'].values():
            if e[0]=='literal': p.L[e[1]]=int(e[1][1:])
    return p
def doc(g,v,W=10**12,C=10**12):
    lits={e[1]:int(e[1][1:]) for d in g['definitions'].values() for e in d['sites'].values() if e[0]=='literal'}
    d=start(g,{**lits},[],v,W,C); return d
# ---- symbolic run of a graph along its accepting path; lanes stay unknown, sums are linear forms
def guards(g):
    S=g['definitions']['main']['sites']; s=g['definitions']['main']['root']; env={}; out=[]
    def ev(s):
        e=S[s]
        if e[0]=='literal': return ({},int(e[1][1:]))
        if e[0]=='local': n=e[1].split('.',1)[1]; return 'INPUT' if n=='p' else env[n]
        if e[0]=='length': assert ev(e[1])=='INPUT'; return ({'len':1},0)
        if e[0]=='get':
            assert ev(e[1])=='INPUT'; i=ev(e[2]); assert not i[0]; return ({i[1]:1},0)
        if e[0]=='prim' and e[1]=='add':
            a,b=map(ev,e[2]); d=dict(a[0])
            for k,v in b[0].items(): d[k]=d.get(k,0)+v
            return (d,a[1]+b[1])
        raise ValueError(e)
    while 1:
        e=S[s]
        if e[0]=='let': env[s]=ev(e[1]); s=e[2]
        elif e[0]=='case_of':
            c=S[e[1]]; assert c[:2]==['prim','compare'] and e[2]=='order' and len(e[3])==1 and e[3][0][0]==1 and ev(e[4])==({},0)
            out.append((s,ev(c[2][0]),ev(c[2][1]))); s=e[3][0][1]
        else: assert ev(s)==({},1); return out
