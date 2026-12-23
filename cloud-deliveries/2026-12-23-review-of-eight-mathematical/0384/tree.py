"""Expression trees for edition 3, their translation to a program document, and a random generator.
Tree: ('local',x) ('lit',value) ('let',x,A,B) ('call',f,[A..]) ('tuple',[A..]) ('case',c,t,A) ('length',A) ('get',A,B)
      ('prim',op,A,B)  ('twice',op,A) = one written site for both operands
      ('case_of',S,choice,[(tag,x,B)..],E|None).   x is any fresh name.
Definition: {'params':[..],'root':tree} or {'params':[..],'rules':[(patterns,vars,tree)..]}.
Needs the reviewer's evaluator e3.py: directory in LOOM_TOOLS."""
import os, sys
sys.path.insert(0, os.environ.get('LOOM_TOOLS', '.'))
from e3 import Prog, Case, NONE, start, native, show, bits, h, from_doc
DECL=[['C',3]]
BIG=10**9
class Pool:
    def __init__(s): s.raw={}; s.back={}
    def enc(s,v):
        if v in s.back: return s.back[v]
        if type(v) is int: x=v
        elif type(v) is tuple: x=['tuple',[s.enc(y) for y in v]]
        else: x=['case',v.c,{'option':2,'order':3,'truth':2,'C':3}[v.c],v.t,s.enc(v.v)]
        k=f"k{len(s.back)}"; s.raw[k]=x; s.back[v]=k; return k
def subst(a,x,b):
    """b for the reads of x; names are fresh everywhere, so nothing is captured. b is renamed at each place."""
    if a==('local',x): return rename(b) if callable(b) is False else b()
    return mapk(a,lambda c:subst(c,x,b))
def mapk(a,f):
    k=a[0]
    if k in('local','lit'): return a
    if k=='let': return ('let',a[1],f(a[2]),f(a[3]))
    if k=='call': return ('call',a[1],[f(c) for c in a[2]])
    if k=='tuple': return ('tuple',[f(c) for c in a[1]])
    if k=='case': return ('case',a[1],a[2],f(a[3]))
    if k=='length': return ('length',f(a[1]))
    if k=='get': return ('get',f(a[1]),f(a[2]))
    if k=='prim': return ('prim',a[1],f(a[2]),f(a[3]))
    if k=='twice': return ('twice',a[1],f(a[2]))
    if k=='case_of': return ('case_of',f(a[1]),a[2],[(t,x,f(b)) for t,x,b in a[3]],None if a[4] is None else f(a[4]))
    raise ValueError(k)
def kids(a): r=[]; mapk(a,lambda c:(r.append(c),c)[1]); return r
CNT=[0]
def fresh(p='v'): CNT[0]+=1; return f"{p}{CNT[0]}"
def rename(a,m={}):
    if a[0]=='local': return ('local',m.get(a[1],a[1]))
    if a[0]=='let': x=fresh(); return ('let',x,rename(a[2],m),rename(a[3],{**m,a[1]:x}))
    if a[0]=='case_of':
        br=[]
        for t,x,b in a[3]: y=fresh(); br.append((t,y,rename(b,{**m,x:y})))
        return ('case_of',rename(a[1],m),a[2],br,None if a[4] is None else rename(a[4],m))
    return mapk(a,lambda c:rename(c,m))
def count(a,x): return (a==('local',x))+sum(count(c,x) for c in kids(a))
def size(a): return 1+sum(map(size,kids(a)))
def bad14(a):
    """an analysis as an operand of prim, length or get, looked for through let bodies"""
    def peel(b):
        while b[0]=='let': b=b[3]
        return b[0]=='case_of'
    ops={'prim':a[2:],'twice':a[2:],'length':a[1:],'get':a[1:]}.get(a[0],())
    return any(peel(b) for b in ops) or any(bad14(c) for c in kids(a))
def program(defs,entry='m'):
    pool=Pool(); out={}
    for d,D in defs.items():
        S={}
        def put(a,env):
            s=f"s{len(S)}"; S[s]=None; k=a[0]
            if k=='local': S[s]=['local',env[a[1]]]
            elif k=='lit': S[s]=['literal',pool.enc(a[1])]
            elif k=='let': i=put(a[2],env); S[s]=['let',i,put(a[3],{**env,a[1]:f"{d}.{s}"})]
            elif k=='call': S[s]=['call',a[1],[put(c,env) for c in a[2]]]
            elif k=='tuple': S[s]=['tuple',[put(c,env) for c in a[1]]]
            elif k=='case': S[s]=['case',a[1],a[2],put(a[3],env)]
            elif k=='length': S[s]=['length',put(a[1],env)]
            elif k=='get': i=put(a[1],env); S[s]=['get',i,put(a[2],env)]
            elif k=='prim': i=put(a[2],env); S[s]=['prim',a[1],[i,put(a[3],env)]]
            elif k=='twice': i=put(a[2],env); S[s]=['prim',a[1],[i,i]]
            elif k=='case_of':
                j=put(a[1],env)
                br=[[t,put(b,{**env,x:f"{d}.{s}.b{n}"})] for n,(t,x,b) in enumerate(a[3])]
                S[s]=['case_of',j,a[2],br,None if a[4] is None else put(a[4],env)]
            return s
        ps=[f"p_{x}" for x in D['params']]
        if 'root' in D: r=put(D['root'],{x:f"{d}.p_{x}" for x in D['params']}); out[d]={'parameters':ps,'root':r,'sites':S}
        else:
            rs=[]
            for n,(pats,vs,b) in enumerate(D['rules']): rs.append({'patterns':pats,'body':put(b,{v:f"{d}.r{n}.{v}" for v in vs})})
            out[d]={'parameters':ps,'rules':rs,'sites':S}
    return {'entry':entry,'definitions':out},pool
def run(defs,v,W=None,C=None):
    p,pool=program(defs); P=Prog(p['definitions'],p['entry'])
    for x,k in pool.back.items(): P.L[k]=x
    return P.run(v,W,C)
def doc(defs,v,W=BIG,C=BIG): p,pool=program(defs); return start(p,pool.raw,DECL,v,W,C)
def nat(defs,v,W=BIG,C=BIG,**k): return native(doc(defs,v,W,C),**k)
# ---- helpers that random expressions may call
L=lambda v:('lit',v)
X=lambda x:('local',x)
E=()
ORD=lambda t:Case('order',t,())
HELP={'inc':{'params':['a'],'root':('prim','add',X('a'),L(1))},
 'ispair':{'params':['a','b'],'root':('case_of',('prim','compare',('length',X('a')),L(2)),'order',[(1,'z1',X('b'))],X('a'))},
 'open':{'params':['a'],'rules':[([['con','option',1,[['var','v']]]],['v'],X('v')),([['var','w']],['w'],('tuple',[X('w')]))]},
 'down':{'params':['n','s'],'root':('case_of',('prim','compare',X('n'),L(0)),'order',[(2,'z2',('call','down',[('prim','sub',X('n'),L(2**69)),('prim','add',X('s'),L(1))]))],X('s'))},
 # not total:
 'only1':{'params':['a'],'rules':[([['con','option',1,[['var','v']]]],['v'],X('v'))]},
 'spin':{'params':['a'],'root':('call','spin',[X('a')])}}
AR={'inc':1,'ispair':2,'open':1,'down':2,'only1':1,'spin':1}
LITS=[0,0,1,1,2,3,5,8,255,256,1000003,2**40-1,(),(1,2),NONE,Case('option',1,4),ORD(0),ORD(1),ORD(2)]
def gen(R,env,z,nat=False,total=True,op=False):
    """random expression; nat only makes a number likely; op: position where a case_of is refused"""
    if z<=0 or R.random()<.12: return X(R.choice(env)) if env and R.random()<.6 else L(R.choice(LITS[:12] if nat or R.random()<.6 else LITS))
    ks=['prim']*4+['call','let','length','get'] if nat else ['prim']*3+['tuple','tuple','case','length','get','call','let']
    if not op: ks+=['case_of']*2
    k=R.choice(ks); g=lambda **q:gen(R,env,z-1,total=total,**q)
    if k=='prim': return ('prim',R.choice(['add','sub'] if nat else ['add','sub','compare']),g(nat=True,op=True),g(nat=True,op=True))
    if k=='tuple': return ('tuple',[g() for _ in range(R.randint(0,3))])
    if k=='case': c=R.choice([('option',2),('order',3),('C',3)]); return ('case',c[0],R.randrange(c[1]),g())
    if k=='length': return ('length',g(op=True))
    if k=='get': return ('get',g(op=True),g(nat=True,op=True))
    if k=='call': f=R.choice(['inc','ispair','open','down']+([] if total else ['only1','only1','spin'])); return ('call',f,[g(nat=nat) for _ in range(AR[f])])
    if k=='let': x=fresh(); return ('let',x,g(nat=R.random()<.5),gen(R,env+[x],z-1,nat,total,op))
    c=R.choice([('option',2),('order',3)]); sub=('prim','compare',g(nat=True,op=True),g(nat=True,op=True)) if c[0]=='order' else g()
    tg=R.sample(range(c[1]),R.randint(0,c[1])); br=[]
    for t in tg: x=fresh(); br.append((t,x,gen(R,env+[x],z-1,nat,total)))
    return ('case_of',sub,c[0],br,None if len(tg)==c[1] and R.random()<.5 else g(nat=nat))
def value(R,z=2,nat=False):
    if nat or z==0 or R.random()<.6: return R.choice([0,0,1,1,2,3,4,7,8,R.getrandbits(R.randint(1,70))])
    if R.random()<.5: return tuple(value(R,z-1) for _ in range(R.randint(0,3)))
    return Case(*R.choice([('option',0),('option',1),('order',0),('order',1),('order',2),('C',2)]),R.choice([(),value(R,z-1)]))
