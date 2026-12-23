"""Part B. Own check of the two finite certificates. Usage: cert.py DIR0318 DIR0324"""
import sys,json,random,copy
from itertools import permutations
from collections import Counter,defaultdict
from perm import *
A18,A24=sys.argv[1:3]; random.seed(5)
D=lambda w:inv(w)-maj(w)
# ---- layer: put t (values and places shifted by a) into the cut a of w; growth: then exchange two neighbouring values
def wrap(w,a,t,side=None):
    N=len(t); hi=lambda v:v+N if v>=a else v
    u=[hi(v) for v in w[:a]]+[v+a for v in t]+[hi(v) for v in w[a:]]
    if side:
        p,q=(a-1,a) if side=='left' else (a+N-1,a+N)
        i,j=u.index(p),u.index(q); u[i],u[j]=u[j],u[i]
    return u
def constants(w,a,side=None):
    """derived by hand: see REVIEW.md, section B"""
    L=len(w); ds=descents(w)
    l=int(a>0 and w[a-1]>=a); r=int(a<L and w[a]<a); d=int(a in ds)
    c=sum(v>=a for v in w[:a]); j=sum(i>a for i in ds)
    A=2*c-j-r; C=D(w)+a*(d-l-r); delta=len(ds)-d+l+r
    if side:
        v=a-1 if side=='left' else a; i=w.index(v)
        if i in (a-1,a): return None
        first=i<a                       # does the outer letter stand before the inner block?
        lowfirst=first if side=='left' else not first
        C+=1 if lowfirst else -1
    return (L,a,A,C,delta)
TYPES={'2':(2,),'22':(2,2),'3':(3,),'33':(3,3),'4':(4,),'5':(5,),'6':(6,),'7':(7,)}
words=defaultdict(list)
for n in range(2,8):
    for w in permutations(range(n)): words[ctype(w)].append(w)
def build():
    M={}
    for op in ('22','3','33','4','5','6','7','G'):
        M[op]={}
        for w in words[TYPES.get(op,(4,))]:
            L=len(w); cuts=range(L+1) if op in('22','3','33') else range(1,L)
            for a in cuts:
                for side in (('left','right') if op=='G' else (None,)):
                    k=constants(w,a,side)
                    if k: M[op].setdefault(k,[]).append((w,a,side))
    return M
M=build(); print("distinct maps",{o:len(M[o]) for o in M},"total",sum(map(len,M.values())),"; gadgets",sum(len(g) for o in M for g in M[o].values()))
def laws(const=constants,every=1):
    """exact comparison on real words; inner words: all of size <=3, plus random ones to size 9"""
    pool=[list(t) for n in (1,2,3) for t in permutations(range(n))]
    bad=n=0; gad=[(o,g) for o in M for gs in M[o].values() for g in gs][::every]
    for op,(w,a,side) in gad:
        inner=[pool[random.randrange(len(pool))]]+[random.sample(range(k),k) for k in (4,random.randint(5,9))]
        if side: inner=pool+inner
        for t in inner:
            if side:           # growth asks: least and greatest label in one cycle
                x=0;cy=[]
                while x not in cy: cy.append(x); x=t[x]
                if len(t)-1 not in cy: continue
            n+=1; u=wrap(w,a,t,side); L,a_,A,C,de=const(w,a,side); N=len(t)
            ok=D(u)==D(t)+A*N-a*len(descents(t))+C and len(descents(u))==len(descents(t))+de
            if side:
                want=list(ctype(t)); want.remove(len(cy)); want.append(len(cy)+4)
                x=0;c2=[]
                while x not in c2: c2.append(x); x=u[x]
                ok=ok and len(u)-1 in c2 and len(c2)==len(cy)+4
            else: want=list(ctype(t))+list(ctype(w))
            bad+= not(ok and ctype(u)==tuple(sorted(want)))
    return n,bad
print("layer and growth laws on real words (checked, wrong):",laws())
def wrongc(w,a,side): L,a,A,C,d=constants(w,a,side); return (L,a,A+1,C,d)
print("PLANT A+1:",laws(wrongc,40))
def noside(w,a,side): L,a,A,C,d=constants(w,a,None); return (L,a,A,C,d)
print("PLANT growth sign left out:",laws(noside,1)) 
# state step with x=N-2des, 2D=hN+z
def step(s,k):
    x,h,z=s; L,a,A,C,de=k; H=h+2*A-a
    return (x+L-2*de,H,z+a*x+2*C-H*L)
nb=0
for _ in range(20000):   # the algebra, on arbitrary integers
    N,des,h,L,a,A,C,de=[random.randint(-50,50) for _ in range(8)]; z=2*random.randint(-60,60)+h*N%2
    if (h*N+z)%2: continue
    d=(h*N+z)//2; x2,h2,z2=step((N-2*des,h,z),(L,a,A,C,de)); d2=d+A*N-a*des+C
    nb+= not(2*d2==h2*(N+L)+z2 and x2==N+L-2*(des+de))
print("state equation on random integers, wrong:",nb); assert nb==0
OPS={'2':{'22':'2','3':'3','33':'3','4':'L','5':'L','6':'L','7':'L'},'3':{'33':'3','4':'L','5':'L','6':'L','7':'L'},'L':{'4':'L','5':'L','6':'L','7':'L','G':'L'}}
ROOTPH={'2':'2','22':'2','3':'3','33':'3','4':'L','5':'L','6':'L','7':'L'}
rootstates={}  # (type) -> function state test on all words, by (n-2des, 2D)
rootpairs={t:{(len(w)-2*len(descents(w)),2*D(w)):w for w in words[TYPES[t]]} for t in TYPES}
def rootword(t,s):
    n=sum(TYPES[t]); return rootpairs[t].get((s[0],s[1]*n+s[2]))
def images(S,op,M): return {step(s,k) for s in S for k in M[op]}
def check(C,M=M,full=True):
    """C: roots, states [(phase,set)], edges. Returns list of faults."""
    st=C['states']; F=[]
    if set(C['roots'])!=set(ROOTPH): F.append('roots missing')
    for t,i in C['roots'].items():
        if st[i][0]!=ROOTPH[t]: F.append(('root phase',t))
        for s in st[i][1]:
            if rootword(t,s) is None: F.append(('root state',t,s))
    for i,(p,S) in enumerate(st):
        if not any(s[1]==s[2]==0 for s in S): F.append(('no goal',i))
    seen={}
    for i,o,j in C['edges']:
        if (i,o) in seen: F.append(('double edge',i,o))
        seen[i,o]=j
        if o not in OPS[st[i][0]] or st[j][0]!=OPS[st[i][0]][o]: F.append(('phase',i,o,j)); continue
        miss=st[j][1]-images(st[i][1],o,M)
        if miss: F.append(('edge',i,o,j,len(miss)))
    for i,(p,S) in enumerate(st):
        for o in OPS[p]:
            if (i,o) not in seen: F.append(('edge missing',i,o))
    return F
def load18():
    c=json.load(open(A18+'/TRIMMED.json')); return {'roots':c['roots'],'edges':[tuple(e) for e in c['edges']],'states':[(p,{tuple(s) for s in S}) for p,S in c['states']]}
C=load18(); f=check(C); st=C['states']
print("0318: rows",len(st),"edges",len(C['edges']),"memberships",sum(len(S) for _,S in st),"triples",len(set().union(*(S for _,S in st))),"roots",len(C['roots']),"FAULTS",f); assert not f
# the printed table of PROOF.md equals the JSON
import re
txt=open(A18+'/PROOF.md').read(); ids={int(a):tuple(map(int,b.split(','))) for a,b in re.findall(r'(\d+)=\(([^)]*)\)',txt.split('State IDs:')[1].split('\n')[0])}
rows=[(int(a),p,{ids[int(x)] for x in s.split(',')},[(o,int(j)) for o,j in re.findall(r'(\w+)→(\d+)',e)]) for a,p,s,e in re.findall(r'^\|(\d+)\|(\w)\|([\d,]+)\|(.*)\|$',txt,re.M)]
assert [(p,S) for _,p,S,_ in rows]==st and [(i,o,j) for i,_,_,e in rows for o,j in e]==C['edges']; print("table in PROOF.md = TRIMMED.json")
# plants
r=Counter()
for i,(p,S) in enumerate(st):
    for s in S:
        c=copy.deepcopy(C); c['states'][i][1].discard(s); r['state removed: '+('caught' if check(c) else 'still a valid certificate')]+=1
print("PLANT",dict(r))
r=Counter()
for n,(i,o,j) in enumerate(C['edges']):
    c=dict(C); e=list(C['edges']); j2=(j+1)%37; e[n]=(i,o,j2); c['edges']=e
    same=st[j2][0]==st[j][0] and st[j2][1]<=images(st[i][1],o,M)
    r['edge changed to next row: '+('caught' if check(c) else 'accepted')+(' (target truly contained)' if same else '')]+=1
print("PLANT",dict(r))
c=dict(C); c['edges']=C['edges'][:50]+C['edges'][51:]; print("PLANT edge left out:",check(c))
M2={o:{(L,a,A,C0+1,d):1 for (L,a,A,C0,d) in M[o]} for o in M}; print("PLANT every C+1: faults",len(check(C,M2)))
M2=dict(M); M2['22']={(L,a,A,C0,d+1):1 for (L,a,A,C0,d) in M['22']}; print("PLANT delta+1 for 22 only: faults",len(check(C,M2)))
# every partition by the grammar, words carried along
def recipe(part):
    m=Counter(part); two,three=m[2],m[3]; ops=[]
    if two: ops+=['22' if two%2==0 else '2']+['22']*((two-1)//2)
    if three:
        if ops: ops+=(['3'] if three%2 else [])+['33']*(three//2)
        else: ops+=['3' if three%2 else '33']+['33']*((three-1)//2)
    for k in sorted(m):
        if k>=4:
            for _ in range(m[k]): ops+=[str(4+k%4)]+['G']*((k-4-k%4)//4)
    return ops
def build_word(part,C,edges):
    ops=recipe(part)
    if not ops: return list(range(sum(part)))
    i=C['roots'][ops[0]]; cur={s:list(rootword(ops[0],s)) for s in C['states'][i][1]}
    for o in ops[1:]:
        j=edges[i,o]; new={}
        for s in cur:
            for k,g in M[o].items():
                t=step(s,k)
                if t in C['states'][j][1] and t not in new:
                    w,a,side=g[0]; new[t]=wrap(w,a,cur[s],side)
        assert set(new)==C['states'][j][1]; i,cur=j,new
        for (x,h,z),u in cur.items(): assert x==len(u)-2*len(descents(u)) and 2*D(u)==h*len(u)+z
    u=next(u for s,u in cur.items() if s[1]==s[2]==0); return u+list(range(len(u),len(u)+Counter(part)[1]))
E={(i,o):j for i,o,j in C['edges']}; n=0
for N in range(1,15):
    for a in partitions(N):
        u=build_word(a,C,E); assert ctype(u)==a and inv(u)==maj(u); n+=1
for a in [(2,)*7+(3,)*5+(9,14,14),(31,),(5,5,6,23),(3,)*8,(1,1,2,3,19)]:
    u=build_word(a,C,E); assert ctype(u)==tuple(sorted(a)) and inv(u)==maj(u); n+=1
print("0318: words built through the graph, all partitions n<=14 and 5 larger:",n,"all right")
# ---- 0324
J=lambda f:[json.loads(l) for l in open(A24+'/'+f)]
cores=[{tuple(s) for s in S} for S in J('ORIGINAL-CORES-01.jsonl')]; print("0324 cores",[len(c) for c in cores],"goals",[sorted(s[0] for s in c if s[1]==s[2]==0) for c in cores])
def corecheck(cores,M=M):
    F=[]
    for p in (0,1):
        for o in ('22','33','4','5','6','7','G'):
            q=(p+{'G':4,'22':4,'33':6}.get(o,0 if not o.isdigit() else int(o)))%2 if o in('G','22','33') else (p+int(o))%2
            if not cores[q]<=images(cores[p],o,M): F.append((p,o))
    return F
print("0324 core inclusions, faults",corecheck(cores)); assert not corecheck(cores)
R=J('ORIGINAL-ROWS-01.jsonl'); ph={2:'2',3:'3',4:'L','L':'L'}
C24={'states':[(ph[r['phase']],{tuple(s) for s in r['states']}) for r in R],'edges':[(i,o,j) for i,r in enumerate(R) for o,j in r['edges'].items()],'roots':{}}
for t in ROOTPH:
    m=[i for i,r in enumerate(R) if r['path']==[t]]; C24['roots'][t]=m[0] if m else None
rr={t:i for t,i,_ in J('ORIGINAL-ROOTS-01.jsonl')}; C24['roots']=rr
print("0324 rows",len(R),"core rows",sum(r['core'] for r in R),"written edges",len(C24['edges']),"memberships",sum(len(S) for _,S in C24['states']))
for r in R:
    if r['core']: assert {tuple(s) for s in r['states']}==cores[r['parity']]
# add what the core inclusions give, then use the same strict check
core_row={(ph[r['phase']],r['parity']):i for i,r in enumerate(R) if r['core']}; have={(i,o) for i,o,_ in C24['edges']}; added=[];lack=[]
for i,(p,S) in enumerate(C24['states']):
    for o in OPS[p]:
        if (i,o) not in have:
            q=(R[i]['parity']+(4 if o in('G','22') else 6 if o=='33' else int(o)))%2; j=core_row.get((OPS[p][o],q))
            if R[i]['core'] and o!='3' and j is not None: added.append((i,o,j))
            else: lack.append((i,o))
full=dict(C24); full['edges']=C24['edges']+added
print("0324 edges from the cores",len(added),"without any support",lack,"FAULTS",check(full)); assert not check(full)
c=copy.deepcopy(cores); c[0].discard((0,0,0)); print("PLANT core state (0,0,0) removed:",corecheck(c)); c=copy.deepcopy(cores); c[1].add((3,1,5)); print("PLANT core state (3,1,5) added:",corecheck(c))
E={(i,o):j for i,o,j in full['edges']}; n=0
for N in range(1,11):
    for a in partitions(N): u=build_word(a,full,E); assert ctype(u)==a and inv(u)==maj(u); n+=1
print("0324: words built through the graph, all partitions n<=10:",n)
