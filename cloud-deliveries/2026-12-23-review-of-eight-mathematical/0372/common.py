"""Shared by the review checks. Environment: E3_TOOLS = folder of e3.py; LOOM_EVAL = reference evaluator.
First argument of every script: the author's delivery folder."""
import os,sys,json
sys.path.insert(0,os.environ['E3_TOOLS'])
import e3
from e3 import Case,NONE,Prog,start,decode
SRC=sys.argv[1]
PROGRAM=json.load(open(os.path.join(SRC,'PROGRAM.json')))
RAW=json.load(open(os.path.join(SRC,'raw','dead-end.start.json')))
assert RAW['program']==PROGRAM
DECL=RAW['declarations']
# literal pool: only the entries the program names, and what they name
def lits(program):
    need=[]
    def add(k):
        if k in need: return
        need.append(k); x=RAW['pool'][k]
        if type(x) is list: [add(y) for y in (x[1] if x[0]=='tuple' else [x[4]])]
    for d in program['definitions'].values():
        for s in d['sites'].values():
            if s[0]=='literal': add(s[1])
    return {k:RAW['pool'][k] for k in need}
def prog(program=PROGRAM,entry=None):
    P=Prog(program['definitions'],entry or program['entry'])
    for k in lits(program): P.L[k]=decode(RAW['pool'],k)
    return P
def doc(value,W=10**9,C=10**9,program=PROGRAM): return start(program,lits(program),DECL,value,W,C)
TRUE=Case('truth',1,())
def verdict(r):
    """1,2,3 = accepted claim; 0 = refused"""
    v=r[1]
    return v.t+1 if r[0]=='result' and type(v) is Case and v.c=='game' and v.v==() else 0
# --- own solver: value iteration. Least fixed point of 'p can force within k moves', both players at once,
#     as numbers: V_k(x) in {1 (P1 forces), 2 (P2 forces), 3 (neither within k)}. Not the author's queue or layers.
def values(R):
    n=len(R); V=[t if t else (0 if M else 3-u) for u,t,M in R]; V=[v or 3 for v in V]
    for _ in range(n+1):
        N=[]
        for i,(u,t,M) in enumerate(R):
            if t or not M: N.append(V[i]); continue
            s={V[j] for j in M}
            N.append(u if u in s else 3 if 3 in s else 3-u)
        if N==V: return V
        V=N
    raise AssertionError('no fixed point')
def brute(R):
    """second method: P1 / P2 fix one positional strategy each, all pairs played out."""
    from itertools import product
    n=len(R); own=lambda p:[i for i in range(n) if R[i][0]==p and R[i][2]]
    out=[]
    S1=[dict(zip(own(1),c)) for c in product(*(R[i][2] for i in own(1)))]
    S2=[dict(zip(own(2),c)) for c in product(*(R[i][2] for i in own(2)))]
    def play(x,a,b):
        for _ in range(n+1):
            u,t,M=R[x]
            if t: return t
            if not M: return 3-u
            x=(a if u==1 else b)[x]
        return 3
    for x in range(n):
        if any(all(play(x,a,b)==1 for b in S2) for a in S1): out.append(1)
        elif any(all(play(x,a,b)==2 for a in S1) for b in S2): out.append(2)
        else: out.append(3)
    return out
def ranks(R,V):
    """longest-forced distance by repeated relaxation; own certificate builder"""
    n=len(R); r=[0 if (t or not M) else None for u,t,M in R]
    ch=True
    while ch:
        ch=False
        for i,(u,t,M) in enumerate(R):
            if r[i] is not None or V[i]==3: continue
            if u==V[i]:
                c=[r[j] for j in M if V[j]==u and r[j] is not None]
                if c: r[i]=min(c)+1; ch=True
            elif all(r[j] is not None for j in M): r[i]=max(r[j] for j in M)+1; ch=True
    return [0 if x is None else x for x in r]
def cert(R,V=None):
    V=V or values(R); r=ranks(R,V); n=len(R); C=[]
    for i,(u,t,M) in enumerate(R):
        if t or not M: C.append((V[i],0,n))
        elif V[i]==3: C.append((3,0,next(k for k,j in enumerate(M) if V[j]==3)))
        elif V[i]==u: C.append((u,r[i],next(k for k,j in enumerate(M) if V[j]==u and r[j]<r[i])))
        else: C.append((V[i],r[i],n))
    return tuple(C)
