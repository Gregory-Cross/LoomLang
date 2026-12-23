"""Second half of boxes.py: planarity, polynomials, codes, groups. Called by boxes.py."""
import sys, itertools as I, math, json, random
M=sys.modules.get("boxes") or __import__("__main__")
Box=M.Box; R=random.Random(1371)
# ---- planarity
def rotcert(n,E,rot,roots=None):
    """evidence from a rotation system; darts 2i, 2i+1; faces by twin, then next in the rotation"""
    m=len(E);tail=[x for u,v in E for x in (u,v)];pos={d:i for r in rot for i,d in enumerate(r)}
    nx=lambda d:(lambda r,j:r[(j+1)%len(r)])(rot[tail[d^1]],pos[d^1])
    seen={};F=[]
    for d in range(2*m):
        if d in seen:continue
        f=[]
        while d not in seen:seen[d]=(len(F),len(f));f.append(d);d=nx(d)
        F.append(f)
    dt=[[tail[d],pos[d],*seen[d],d^1] for d in range(2*m)]
    fo=[None]*n;comps=0
    for r in roots or range(n):
        if fo[r]:continue
        fo[r]=[r,0,m];comps+=1;Q=[r]
        for u in Q:
            for i,(a,b) in enumerate(E):
                for x,y in((a,b),(b,a)):
                    if x==u and not fo[y]:fo[y]=[r,fo[u][1]+1,i];Q.append(y)
    iso=sum(not r for r in rot)
    return {'rotations':[list(r) for r in rot],'darts':dt,'faces':F,'forest':fo},(n-m+len(F)+iso==2*comps)
def rots(n,E):
    D=[[] for _ in range(n)]
    for i,(u,v) in enumerate(E):D[u].append(2*i);D[v].append(2*i+1)
    return I.product(*[[r[:1]+list(p) for p in I.permutations(r[1:])] for r in D])
K5=[[i,j] for i,j in I.combinations(range(5),2)];K33=[[i,j] for i in range(3) for j in range(3,6)]
def subcert(n,E,kind,br,paths):
    own=[[0,0] for _ in range(n)]
    for i,b in enumerate(br):
        if b<n:own[b]=[1,i]
    for p,(vs,_) in enumerate(paths):
        for j,v in enumerate(vs[1:-1],1):
            if v<n:own[v]=[p+2,j]
    return {'branches':br,'paths':[[list(a),list(b)] for a,b in paths],'owners':own}
def walks(n,E,a,b,L):
    out=[]
    def go(vs,es):
        if vs[-1]==b and es:out.append((vs,es))
        if len(es)<L:
            for i,(u,v) in enumerate(E):
                for x,y in {(u,v),(v,u)}:
                    if x==vs[-1]:go(vs+[y],es+[i])
    go([a],[]);return out
def planarity():
    b=Box('planar: all multigraphs with n 1..3 and 0..3 edges, loops allowed, every rotation system; accepted exactly when Euler holds in each component')
    for n in (0,1,2,3):
        P=[[u,v] for u in range(n) for v in range(n) ]
        for m in range(4):
            if n==0 and m: continue
            for E in I.combinations_with_replacement(P,m):
                E=list(E)
                for r in rots(n,E):
                    c,sph=rotcert(n,E,r);x=b.case('planarity',{'n':n,'edges':E,'claim':'planar'},c,True,sph)
                    if (x is True)!=sph:b.c['VERDICT DIFFERS FROM EULER']+=1
    b.end()
    b=Box('planar claimed of K33 and K5 (every rotation system) and of K33 with one more vertex; honest faces, then a face cut open, two faces joined, a false root')
    for n,E,s in ((6,K33,1),(5,K5,.05),(7,K33+[[6,0]],.3)):
        for r in rots(n,E):
            c,sph=rotcert(n,E,r);assert not sph
            q={'n':n,'edges':E,'claim':'planar'};b.case('planarity',q,c,False)
            if R.random()>s:continue
            for k in range(6):
                f=json.loads(json.dumps(c))
                if k in (0,1): # cut one or two faces
                    for _ in range(k+1):
                        i=max(range(len(f['faces'])),key=lambda i:len(f['faces'][i]));x=f['faces'][i];h=R.randrange(1,len(x));f['faces'][i:i+1]=[x[:h],x[h:]]
                if k==2:f['faces']+=[[],[]]
                if k==3:f['faces']+=[f['faces'][0]]*2
                if k in (4,5):
                    for _ in range(k-3):
                        v=R.randrange(n);f['forest'][v]=[v,0,len(E)]
                if k<2:
                    for i,x in enumerate(f['faces']):
                        for j,d in enumerate(x):f['darts'][d][2:4]=[i,j]
                b.case('planarity',q,f,False)
    b.end()
    b=Box('K5 and K33 claimed: K5, K33 honest and with edges subdivided; the same with one edge missing, that path replaced by every walk of up to 3 edges or by a forged one')
    for kind,n0,E0 in(('K5',5,K5),('K33',6,K33)):
        pr=E0
        for sub in range(3):
            n=n0;E=[list(e) for e in E0];paths=[[list(e),[i]] for i,e in enumerate(E0)]
            for _ in range(sub):
                i=R.randrange(len(E0));v=n;n+=1;vs,es=paths[i];a=vs[-1];last=es[-1];E[last]=[vs[-2],v];E.append([v,a]);paths[i]=[vs[:-1]+[v,a],es+[len(E)-1]]
            q={'n':n,'edges':E,'claim':kind};c=subcert(n,E,kind,list(range(n0)),paths);b.case('planarity',q,c,True,True)
            for miss in range(len(E0)):
                # take away the first edge of path miss: what is left has too few edges for the subdivision
                gone=paths[miss][1][0];E2=[e for i,e in enumerate(E) if i!=gone];ren=lambda i:i-(i>gone)
                pp=[[p[0],[ren(i) for i in p[1] if i!=gone]] for p in paths]
                a,z=pr[miss];cand=walks(n,E2,a,z,3)+[([a,z],[0]),([a,z],[len(E2)]),([a,z],[]),([a],[]),([],[]),([a,z],[ren(paths[(miss+1)%len(E0)][1][0])])]
                q={'n':n,'edges':E2,'claim':kind}
                for w in cand:
                    b.case('planarity',q,subcert(n,E2,kind,list(range(n0)),pp[:miss]+[w]+pp[miss+1:]),False)
                    c=subcert(n,E2,kind,list(range(n0)),pp[:miss]+[w]+pp[miss+1:])
                    for i in range(n0):c['owners'][i]=[1,i]
                    b.case('planarity',q,c,False)
            if kind=='K5':
                b.case('planarity',{'n':5,'edges':K5,'claim':'K33'},subcert(5,K5,'K33',[0,1,2,3,4,0],[([i,j],[0]) for i in range(3) for j in (3,4,0)]),False)
        # few vertices, many parallel edges and loops, repeated branches
        for n in (1,2,3,4):
            for _ in range(200):
                E=[[R.randrange(n),R.randrange(n)] for _ in range(12)];br=[R.randrange(n) for _ in range(n0)]
                pa=[]
                for i,j in pr:
                    w=walks(n,E,br[i],br[j],1);pa.append(R.choice(w) if w else ([br[i],br[j]],[0]))
                b.case('planarity',{'n':n,'edges':E,'claim':kind},subcert(n,E,kind,br,pa),False)
    b.end()
# ---- polynomials
def pmul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):r[i+j]+=x*y
    return r
def divides(g,f):
    f=list(f)
    while len(f)>=len(g):
        c=f[-1]
        for i in range(len(g)):f[len(f)-len(g)+i]-=c*g[i]
        f.pop()
    return not any(f)
def reducible(f):
    """monic f of degree 1..4 over Z, search of monic factors of degree 1 and 2 within the root bound"""
    n=len(f)-1;B=1+max(map(abs,f[:-1]))
    if n>=2 and any(divides([a,1],f) for a in range(-B,B+1)):return True
    return n>=4 and any(divides([c,a,1],f) for c in range(-B*B,B*B+1) if c and f[0]%c==0 for a in range(-2*B,2*B+1))
def polynomial():
    b=Box('factor: monic f of degree 1..3, coefficients -2..2; a and b of length 0..3 entries -2..2 (sampled 1 in 4), and the true products')
    L=[list(x) for l in range(4) for x in I.product(range(-2,3),repeat=l)]
    for n in (1,2):
        for lo in I.product(range(-2,3),repeat=n):
            f=[*lo,1];T=reducible(f)
            for a in L:
                if len(a)==3 and R.random()>.3:continue
                for c in L:
                    if len(c)>1 and len(a)+len(c)>4 or R.random()>.25:continue
                    b.case('polynomial',{'coefficients':f,'claim':'factor'},{'a':a,'b':c},T,len(a)>1<len(c) and a[-1]==1==c[-1] and pmul(a,c)==f)
    for lo in I.product(range(-2,3),repeat=3):
        f=[*lo,1];T=reducible(f)
        for a0 in range(-4,5):
            for c in I.product(range(-3,4),repeat=2):
                p=pmul([a0,1],[*c,1])
                if p==f or R.random()<.01:b.case('polynomial',{'coefficients':f,'claim':'factor'},{'a':[a0,1],'b':[*c,1]},T,p==f)
    b.end()
    b=Box('eisenstein: monic f of degree 1..4, coefficients -4..4 (degree 4: 1 in 6), prime 0..9, shift 0..3')
    for n in (1,2,3,4):
        for lo in I.product(range(-4,5),repeat=n):
            if n==4 and R.random()>.16 or n==3 and R.random()>.6:continue
            f=[*lo,1];T=not reducible(f)
            for s in range(4):
                g=[0]
                for c in reversed(f):
                    g=pmul(g,[s,1]);g[0]+=c
                g=g[:n+1]
                for p in range(10):
                    ok=p in(2,3,5,7) and s<2 and all(x%p==0 for x in g[:-1]) and g[0]%(p*p)!=0
                    if ok or p in (0,1,4,6,8,9) and R.random()<.1 or R.random()<.05:b.case('polynomial',{'coefficients':f,'claim':'eisenstein'},{'prime':p,'shift':s},T,ok)
    b.end()
    b=Box('mod: reducible f of degree 2..6 as products, with every way to write f mod p as 1..3 monic factors (p 2 and 3), p 0..9 with f itself as the only factor, one or two rows; and irreducible f of degree 1..4')
    mon={p:{d:[[*x,1] for x in I.product(range(p),repeat=d)] for d in range(1,5)} for p in (2,3)}
    def splits(f,p):
        """all factor lists of f mod p with 1..3 monic factors, irreducible or not"""
        n=len(f)-1;t=[x%p for x in f];out=[[t]]
        for d in range(1,min(4,n-1)+1):
            for a in mon[p][d]:
                # divide mod p
                r=t[:];q=[0]*(n-d+1)
                for i in range(n-d,-1,-1):
                    q[i]=r[i+d]%p
                    for j in range(d+1):r[i+j]=(r[i+j]-q[i]*a[j])%p
                if not any(r):
                    out.append([a,q])
                    if len(q)>2 and len(out)<40:out+= [[a]+s for s in splits(q,p) if len(s)==2]
        return out
    for k in range(700):
        n=R.randint(2,6);d=R.randint(1,n-1)
        f=pmul([*[R.randint(-3,3) for _ in range(d)],1],[*[R.randint(-3,3) for _ in range(n-d)],1])
        q={'coefficients':f,'claim':'mod'};S={p:splits(f,p) for p in (2,3)}
        for p in (2,3):
            for s in R.sample(S[p],min(8,len(S[p]))):b.case('polynomial',q,{'rows':[{'prime':p,'factors':s}]},False)
        b.case('polynomial',q,{'rows':[]},False)
        for p in range(10):b.case('polynomial',q,{'rows':[{'prime':p,'factors':[[x%p if p else abs(x) for x in f]]}]},False)
        for _ in range(4):b.case('polynomial',q,{'rows':[{'prime':p,'factors':R.choice(S[p])} for p in (2,3)]},False)
    for k in range(400):
        n=R.randint(1,4);f=[*[R.randint(-3,3) for _ in range(n)],1];T=not reducible(f)
        for p in (2,3):
            for s in splits(f,p)[:6]:b.case('polynomial',{'coefficients':f,'claim':'mod'},{'rows':[{'prime':p,'factors':s}]},T)
        for p in (4,5,6,7,9):b.case('polynomial',{'coefficients':f,'claim':'mod'},{'rows':[{'prime':p,'factors':[[x%p for x in f]]}]},T)
    b.end()
# ---- codes
def span(G,n):
    r=[[0]*n]
    for g in G:r+=[[a^c for a,c in zip(x,g)] for x in r]
    return r
def mind(G,n):
    """least weight of a word that is not zero; None if there is none"""
    return min((sum(x) for x in span(G,n) if any(x)),default=None)
def strong(G,n,H,q,t):
    S=[]
    for l in range(t+1):
        for s in I.combinations(range(n),l):S.append([list(s),0])
    for r in S:
        syn=[sum(h[i] for i in r[0])%2 for h in H];v=0
        for x in syn:v=2*v+x
        r[1]=v
    idx=sorted(range(len(S)),key=lambda i:S[i][1])
    for p,i in enumerate(idx):S[i].append(p)
    return [H,q,t,S,idx]
def code():
    b=Box('code: n 0..4, 0..2 generators (every G; n=4 with two: 1 in 3), d 0..5; plain with true table and tables changed in one bit, one row less, one more; too-large; zero; every witness coefficient, true word or another word')
    c2=Box('strong and extension: the same G with n 1..3 and n=4 (1 in 8); every H of 0..2 rows (n up to 3) or 1 in 12; q 0..5, t 0..2 with d=2t+q')
    for n in range(5):
        V=[list(x) for x in I.product((0,1),repeat=n)]
        for m in (0,1,2):
            for G in I.product(V,repeat=m):
                if n==4 and m==2 and R.random()>.33:continue
                G=list(G);D=mind(G,n);tab=span(G,n)
                wit=[[list(c),[sum(a*g[j] for a,g in zip(c,G))%2 for j in range(n)]] for c in I.product((0,1),repeat=m)]
                bad=[[w[0],R.choice(V)] for w in wit]+[[[1]*(m+1),V[-1]],[[2]*m,[0]*n],[]]
                lows=[(tab,1),(tab[1:],0),(tab[:-1],0),([tab[-1]]*len(tab),0),([],0),(tab+tab,0),([[1]*n]*len(tab),0)]
                if n:
                    f=[r[:] for r in tab];f[-1][R.randrange(n)]^=1;lows.append((f,0))
                for d in range(6):
                    for w in wit+bad:
                        for lo,h in lows:
                            b.case('code',{'n':n,'G':G,'d':d,'claim':'plain'},{'witness':w,'lower':lo},D is not None and D==d,h and w in wit and D==d and sum(w[1])==d)
                        b.case('code',{'n':n,'G':G,'d':d,'claim':'too-large'},{'witness':w,'lower':[]},D is not None and D<d,w in wit and any(w[1]) and sum(w[1])<d)
                b.case('code',{'n':n,'G':G,'d':0,'claim':'zero'},{'witness':[],'lower':[]},D is None,D is None)
                if n==0 or n==4 and R.random()>.12:continue
                for r in (0,1,2):
                    for H in I.product(V,repeat=r):
                        if n==4 and R.random()>.08:continue
                        H=list(H)
                        for t in range(3):
                            for q in range(6):
                                d=2*t+q
                                if q not in(1,2,4) and R.random()>.2:continue
                                for w in [x for x in wit if sum(x[1])==d] or wit[:1]:
                                    if d:c2.case('code',{'n':n,'G':G,'d':d,'claim':'strong'},{'witness':w,'lower':strong(G,n,H,q,t)},D==d)
                                    X=[g+[sum(g)%2] for g in G]
                                    if d>1 and r<2:
                                        H2=[[*h,R.randint(0,1)] for h in H]+[[1]*(n+1)]
                                        c2.case('code',{'n':n,'G':G,'d':d-1,'claim':'extension'},{'witness':w if sum(w[1])==d-1 else next((x for x in wit if sum(x[1])==d-1),w),'lower':[X,strong(X,n+1,H2,q,t)]},D==d-1)
    b.end();c2.end()
# ---- groups
def isgroup(T):
    n=len(T);r=range(n)
    return all(T[0][a]==a==T[a][0] for a in r) and all(sorted(x)==list(r) for x in T) and all(T[T[a][b]][c]==T[a][T[b][c]] for a in r for b in r for c in r)
def inv(T):
    n=len(T);return [next((b for b in range(n) if T[a][b]==0==T[b][a]),next((b for b in range(n) if T[a][b]==0),0)) for a in range(n)]
def words(T,gens):
    w=[[0,0,0]];seen=[0];k=0
    while k<len(seen):
        for i,x in enumerate(gens):
            y=T[seen[k]][x]
            if y not in seen:seen.append(y);w.append([y,k,i])
        k+=1
    return w
def ev(T,g=None):return {'inverse':inv(T),'generators':g or [],'words':words(T,g) if g is not None else []}
def order(T,a):
    x=a;k=1
    while x:x=T[x][a];k+=1;assert k<=len(T)
    return k
def relabel(T,p):
    n=len(T);q=[p.index(i) for i in range(n)];return [[p[T[q[a]][q[b]]] for b in range(n)] for a in range(n)]
def groups():
    b=Box('groups: all tables of order 1..2, order 3 (all with zero as identity, 1 in 12 of the others), all reduced Latin squares of order 4 and 5; A = B, certificate the identity; full and with every generator set of up to 2')
    def latin(n):
        def go(T):
            if len(T)==n:yield [r[:] for r in T];return
            i=len(T)
            for p in I.permutations(range(n)):
                if p[0]==i and all(p[j]!=r[j] for r in T for j in range(n)):yield from go(T+[list(p)])
        yield from go([list(range(n))])
    Ts=[]
    for n in (1,2,3):
        for x in I.product(range(n),repeat=n*n):
            T=[list(x[i*n:i*n+n]) for i in range(n)]
            if n==3 and not all(T[0][a]==a==T[a][0] for a in range(3)) and R.random()>.08:continue
            Ts.append(T)
    gr={}
    for n in (4,5):
        for T in latin(n):Ts.append(T)
    for T in Ts:
        n=len(T);G=isgroup(T);b.c['tables that are groups' if G else 'tables that are not']+=1
        if G:gr.setdefault(n,[]).append(T)
        q={'A':T,'B':T,'claim':'iso','method':'full'};b.case('groups',q,{'A':ev(T),'B':ev(T),'certificate':list(range(n))},G,G)
        for l in (0,1,2):
            for g in I.product(range(n),repeat=l):
                full=len(words(T,list(g)))==n
                b.case('groups',dict(q,method='generators'),{'A':ev(T,list(g)),'B':ev(T,list(g)),'certificate':list(range(n))},G,G and full)
    b.end()
    b=Box('two groups of order 1..5 (all tables with zero as identity) and all pairs; every bijection or map (order up to 3: every map); noniso with every k 0..n+1 and counts 0..n')
    for n,L in gr.items():
        for A in L:
            for B in L:
                if n==5 and R.random()>.5:continue
                iso=any(relabel(A,list(p))==B for p in I.permutations(range(n)) if p[0]==0)
                for p in (I.product(range(n),repeat=n) if n<4 else I.permutations(range(n))):
                    if n==5 and p[0] and R.random()>.05:continue
                    b.case('groups',{'A':A,'B':B,'claim':'iso','method':'full'},{'A':ev(A),'B':ev(B),'certificate':list(p)},iso,relabel(A,list(p))==B if len(set(p))==n else False)
                for k in range(n+2):
                    ca,cb=[sum(order(T,a)==k for a in range(n)) for T in (A,B)]
                    for x in {(ca,cb),(ca,cb+1),(cb,ca+1),(0,1),(1,2)}:
                        b.case('groups',{'A':A,'B':B,'claim':'noniso','method':'full'},{'A':ev(A),'B':ev(B),'certificate':[k,*x]},not iso,x==(ca,cb) and ca!=cb)
    b.end()
    # non-groups against groups in a noniso claim: refused as well?
    b=Box('noniso claimed where A is a loop of order 5 that is no group, B the group (the claim speaks of groups, so it counts as false)')
    for A in (T for T in Ts if len(T)==5 and not isgroup(T)):
        for B in gr[5]:
            for k in (2,5):b.case('groups',{'A':A,'B':B,'claim':'noniso','method':'full'},{'A':ev(A),'B':ev(B),'certificate':[k,1 if k==2 else 3,0 if k==2 else 4]},False)
    b.end()
BOX=dict(planarity=planarity,polynomial=polynomial,code=code,groups=groups)
