"""Input maker and my own oracle for 0330. RESULT = folder of the delivered result (environment variable)."""
import os,sys,json,itertools,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from graphs import *
R=os.environ['RESULT'];PROG=json.load(open(R+'/PROGRAM.json'))
START=json.load(open(R+'/starts/unit-max-sparse.json'))
POOL={k:v for k,v in START['pool'].items() if not k.startswith('v0')};DECL=START['declarations']
CONST=pool_value(POOL);LARGEST,NOCOMP=CONST['largest'],CONST['no-complete']
def val(j): return j if type(j) is int else K(j[0],j[1],val(j[2])) if len(j)==3 and isinstance(j[0],str) else tuple(map(val,j))
def obj(m,n,edges,sparse,kind,A,B):
    g=tuple(tuple(j for j in range(1,n+1) if (i,j) in edges) if sparse else tuple(int((i,j) in edges) for j in range(1,n+1)) for i in range(1,m+1))
    return (m,n,K('representation',int(sparse),g),K('certificate',kind,(tuple(A),tuple(B))))
@functools.lru_cache(None)
def nu(rows,used=0):                       # largest matching by trying every choice, no augmenting paths
    if not rows: return 0
    return max([nu(rows[1:],used)]+[1+nu(rows[1:],used|1<<j) for j in rows[0] if not used>>j&1])
def meaning(x):
    """None: x is no well formed input. Else (claim true?, certificate proves it?) by sets, written apart from the program."""
    try:
        m,n,g,c=x;ok=lambda a:type(a) is int
        if not(ok(m) and ok(n) and g.ch=='representation' and c.ch=='certificate' and type(g.v) is tuple and len(g.v)==m): return None
        E=set()
        for i,r in enumerate(g.v,1):
            if type(r) is not tuple or not all(map(ok,r)): return None
            if g.t==0:
                if len(r)!=n or set(r)-{0,1}: return None
                E|={(i,j) for j,e in enumerate(r,1) if e}
            else:
                if any(not 1<=e<=n for e in r) or any(a>=b for a,b in zip(r,r[1:])): return None
                E|={(i,j) for j in r}
        size=nu(tuple(tuple(sorted(j for a,j in E if a==i)) for i in range(1,m+1)))
        A,B=c.v
        if len(A)!=m or len(B)!=n or any(type(p) is not tuple or len(p)!=2 or not all(map(ok,p)) or p[1]>1 for p in A+B): return (None,False)
        C={('L',i) for i,p in enumerate(A,1) if p[1]}|{('R',j) for j,p in enumerate(B,1) if p[1]}
        MA={(i,p[0]) for i,p in enumerate(A,1) if p[0]};MB={(p[0],j) for j,p in enumerate(B,1) if p[0]}
        if c.t==0:
            # truth of the claim: the edge set named by the certificate is a matching of G of greatest size
            true=MA==MB and MA<=E and len({j for _,j in MA})==len(MA)==size
            return true,true and all(('L',i) in C or ('R',j) in C for i,j in E) and len(C)==len(MA)
        S={i for a,i in C if a=='L'};T={i for a,i in C if a=='R'}
        return size<m,not MA and not MB and {j for i,j in E if i in S}<=T and len(T)<len(S)
    except (TypeError,AttributeError,ValueError): return None
def graphs_of(m,n):
    cells=[(i,j) for i in range(1,m+1) for j in range(1,n+1)]
    for b in range(1<<len(cells)): yield frozenset(c for t,c in enumerate(cells) if b>>t&1)
