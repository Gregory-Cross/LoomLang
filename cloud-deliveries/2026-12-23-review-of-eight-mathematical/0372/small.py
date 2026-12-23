"""All small games against all certificates in a box. usage: small.py SRC part
 one    n=1, every field from a wide box with wrong kinds, whole program
 two    n=2, all well-formed games, all labels 1..3, ranks 0..2, choices 0..2, all starts 0..2, all claims 1..3, whole program
 three  n=3, all games; row proof by the program's own stateProof, joined here; joined verdict compared with whole program on random draws
 rand   n=4..8 random games, true and mutated certificates, whole program
 planted  the same 'two' part with a planted fault must fail"""
from common import *
import itertools,random,time
from collections import Counter
prod=itertools.product
def rows(n):
    subs=[tuple(j for j in range(n) if m>>j&1) for m in range(1<<n)]
    return [(u,t,()) for u in (1,2) for t in (1,2,3)]+[(u,0,M) for u in (1,2) for M in subs]
def wellformed(R):
    n=len(R)
    return n>0 and all(type(r) is tuple and len(r)==3 and type(r[0]) is int and r[0] in (1,2) and type(r[1]) is int and 0<=r[1]<=3 and type(r[2]) is tuple and all(type(j) is int and 0<=j<n for j in r[2]) and list(r[2])==sorted(set(r[2])) and not (r[1] and r[2]) for r in R)
def report(name,cnt,t): print(name,dict(cnt),'%.1fs'%(time.time()-t),flush=True)
def one(P):
    t=time.time(); c=Counter(); bad=[]
    o=[0,1,2,3,(),NONE]; mv=[(),(0,),(1,),(0,0),(0,1),((),),0,NONE]; lab=[0,1,2,3,4,()]; rk=[0,1,2,(),NONE]; 
    for u,e,M in prod(o,[0,1,2,3,4,()],mv):
        R=((u,e,M),); wf=wellformed(R); V=values(R) if wf else None
        for l,r,k in prod(lab,rk,rk):
            for s in (0,1,()):
                for w in lab:
                    g=verdict(P.run((R,((l,r,k),),s,w)))
                    ok=wf and type(s) is int and s==0 and type(w) is int and w==V[0]
                    kind=('true' if ok else 'false claim' if wf and w in (1,2,3) and s==0 else 'malformed')+(' accepted' if g else ' refused'); c[kind]+=1
                    if g and not (ok and g==w): bad.append((R,(l,r,k),s,w))
    report('one',c,t); return bad
def two(P):
    t=time.time(); c=Counter(); bad=[]; full=set(); games=list(prod(rows(2),repeat=2))
    assert all(values(R)==brute(R) for R in games)
    certs=list(prod(prod((1,2,3),(0,1,2),(0,1,2)),repeat=2))
    for R in games:
        V=values(R)
        for C in certs:
            for s in (0,1,2):
                for w in (1,2,3):
                    g=verdict(P.run((R,C,s,w))); tr=s<2 and V[s]==w
                    c[('true' if tr else 'start out of range' if s==2 else 'false')+(' accepted' if g else ' refused')]+=1
                    if g:
                        if not tr or g!=w: bad.append((R,C,s,w))
                        full.add((R,s))
    c['games']=len(games); c['(game,start) with an accepted certificate']=len(full); c['(game,start)']=2*len(games)
    # length mismatch and extra fields
    for R in games:
        C=cert(R); w=values(R)[0]; x=(R,C,0,w); assert verdict(P.run(x))==w
        for y in [(R,C[:1],0,w),(R,C+C[1:],0,w),(R,(),0,w),(R,C,0),(R,C,0,w,0),(),7,((),(),0,w),(R,tuple(q+(0,) for q in C),0,w),(tuple(q+(0,) for q in R),C,0,w),(R[:1],C,0,w),(R+R[:1],C,0,w),(R,C[:1]+((),),0,w),(R,C[:1]+(3,),0,w)]:
            g=verdict(P.run(y)); c['shape fault '+('accepted' if g else 'refused')]+=1
            if g: bad.append(y)
    report('two',c,t); return bad
def three():
    t=time.time(); c=Counter(); bad=[]; n=3; S=prog(entry=None); RW=rows(3)
    H=dict(PROGRAM,definitions=dict(PROGRAM['definitions'])); H['definitions']['h']={'parameters':['x'],'root':'c','sites':{'c':['call','stateProof',['a','b','d','e']],**{k:['get',k+'x',k+'i'] for k in 'abde'},**{k+'x':['local','h.x'] for k in 'abde'},**{k+'i':['literal','h'+str(j)] for j,k in enumerate('abde')}}}
    Q=Prog(H['definitions'],'h'); 
    for k in lits(PROGRAM): Q.L[k]=S.L[k]
    for j in range(4): Q.L['h%d'%j]=j
    own=list(prod((1,2,3),range(4),range(4))); lr=list(prod((1,2,3),range(4)))
    ok={}      # (i, own cert, label/rank of the other two) -> rows whose proof passes
    for i in range(3):
        for o in own:
            for a,b in prod(lr,repeat=2):
                C=[a+(0,),b+(0,)]; C.insert(i,o); C=tuple(C); L=[]
                for r in RW:
                    R=[(1,1,())]*3; R[i]=r; c['row proofs']+=1
                    if Q.run((tuple(R),C,3,i))[1]==TRUE: L.append(r)
                ok[i,o,a,b]=L
    seen={}; val={R:values(R) for R in prod(RW,repeat=3)}; assert len(val)==22**3
    rnd=random.Random(1)
    for R in rnd.sample(list(val),2000): assert val[R]==brute(R)
    c['games']=len(val); acc=[]
    for C in prod(own,repeat=3):
        c['certificates']+=1
        A=[ok[0,C[0],C[1][:2],C[2][:2]],ok[1,C[1],C[0][:2],C[2][:2]],ok[2,C[2],C[0][:2],C[1][:2]]]
        if not all(A): continue
        lab=[x[0] for x in C]
        for R in prod(*A):
            c['accepted pairs']+=1; seen[R]=seen.get(R,0)+1
            if val[R]!=lab: bad.append((R,C))
            if rnd.random()<0.005: acc.append((R,C))
    c['games with an accepted certificate']=len(seen); c['most certificates for one game']=max(seen.values())
    # the join against the whole program
    games=list(val)
    for q in range(60000):
        if q%2 and acc: R,C=rnd.choice(acc)
        else: R=rnd.choice(games); C=cert(R)
        if q%3==0:
            C=list(C); i=rnd.randrange(3); C[i]=rnd.choice(own); C=tuple(C)
        s=rnd.randrange(4); w=rnd.randrange(1,4); g=verdict(S.run((R,C,s,w)))
        j=s<3 and all(R[i] in ok[(i,C[i])+tuple(C[k][:2] for k in range(3) if k!=i)] for i in range(3)) and C[s][0]==w
        c['join checked '+('accepted' if g else 'refused')]+=1; assert bool(g)==j,(R,C,s,w)
    report('three',c,t); return bad
def mutate(x,rnd):
    R,C,s,w=x; n=len(R); k=rnd.randrange(9); C=[list(q) for q in C]; R=[list(q) for q in R]; i=rnd.randrange(n)
    if k==0: C[i][0]=rnd.randrange(1,4)
    elif k==1: C[i][1]=rnd.randrange(n+1)
    elif k==2: C[i][2]=rnd.randrange(n+1)
    elif k==3: C[i]=[rnd.randrange(1,4),rnd.randrange(n+1),rnd.randrange(n+1)]
    elif k==4: w=rnd.randrange(1,4)
    elif k==5 and R[i][2]: R[i][2]=tuple(j for j in R[i][2] if j!=rnd.choice(R[i][2]))
    elif k==6 and not R[i][1]: R[i][2]=tuple(sorted({*R[i][2],rnd.randrange(n)}))
    elif k==7: R[i][0]=3-R[i][0]
    else: # flip a whole label class: the tempting lie
        a,b=rnd.sample((1,2,3),2)
        for q in C: q[0]=b if q[0]==a else q[0]
        w=b if w==a else w
    return tuple(map(tuple,R)),tuple(map(tuple,C)),s,w
def game(rnd,n):
    R=[]
    for i in range(n):
        if rnd.random()<.3: R.append((rnd.choice((1,2)),rnd.choice((1,2,3)),()))
        else: R.append((rnd.choice((1,2)),0,tuple(sorted(rnd.sample(range(n),rnd.choice((0,1,1,2,2,3)))))))
    return tuple(R)
def rand(P,N=150000,seed=5):
    t=time.time(); c=Counter(); bad=[]; rnd=random.Random(seed)
    for q in range(N):
        n=rnd.randrange(4,9); R=game(rnd,n); V=values(R); s=rnd.randrange(n); x=(R,cert(R,V),s,V[s])
        if q<3000 and n<6: assert V==brute(R)
        if q%3==0: assert verdict(P.run(x))==V[s]; c['true certificate accepted, value %d'%V[s]]+=1
        for _ in range(rnd.randrange(1,4)): x=mutate(x,rnd)
        g=verdict(P.run(x)); v=values(x[0]); c['mutated '+('true' if v[s]==x[3] else 'false')+(' accepted' if g else ' refused')]+=1
        if g and (v[s]!=x[3] or g!=x[3]): bad.append(x)
    report('rand',c,t); return bad
if __name__=='__main__':
    part=sys.argv[2]
    if part=='planted':
        import copy
        A=copy.deepcopy(PROGRAM); s=A['definitions']['allDraw']['sites']; s['s016']=['literal','true']; b=two(prog(A)); print('PLANTED allDraw ignored: false claims accepted',len(b),b[:1])
        A=copy.deepcopy(PROGRAM); A['definitions']['lt']['sites']
        for k,v in A['definitions']['chosenWin']['sites'].items():
            if v[:2]==['call','lt'] and k!='s001': v[1]='le'
        b=two(prog(A)); print('PLANTED rank may stay equal: false claims accepted',len(b),b[:1])
    else:
        b={'one':lambda:one(prog()),'two':lambda:two(prog()),'three':three,'rand':lambda:rand(prog())}[part]()
        print(part,'BAD',len(b),b[:3])
