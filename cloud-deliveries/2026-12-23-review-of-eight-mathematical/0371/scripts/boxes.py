"""Small boxes through the ten programs of the gallery, each answer compared with a separate computation.
usage: python3 -B boxes.py GALLERY_FOLDER E3_FOLDER [box ...] [--plant]
The question and evidence go through gallery.query and gallery.payload; the program is run by e3.
A case counts as false-shown if the program gives the positive value while the claim is false.
--plant turns the truth of each box into a wrong one; the box must then fail."""
import sys, itertools as I, math, random, json, time, collections, functools
PLANT='--plant' in sys.argv; av=[a for a in sys.argv[1:] if a!='--plant']
sys.path[:0]=[av[0],av[1]]
import gallery as g, e3
CACHE={}
cat={x['name']:x for x in g.load((g.P/'TEMPLATES.json').read_bytes())}
def conv(v):
    if type(v) is int: return v
    if len(v)==4 and v[0]=='case' : return e3.Case(v[1],v[2],conv(v[3]))
    return tuple(map(conv,v))
def show(name,q,e):
    """positive value? (True/False), 'nq' question refused, 'ne' evidence refused by the adapter, 'other' any other value"""
    try: t,ex=g.query(name,q)
    except (ValueError,TypeError,KeyError,IndexError): return 'nq'
    try: v=conv(g.payload(name,q,e))
    except (ValueError,TypeError,KeyError,IndexError): return 'ne'
    if t not in CACHE:
        d=g.load((g.P/cat[t]['template']).read_bytes()); P=e3.Prog(d['program']['definitions'],d['program']['entry'])
        memo={}
        for k in d['pool']: P.L[k]=e3.decode(d['pool'],k,memo)
        CACHE[t]=P
    r=CACHE[t].run(v,10**8,10**8)
    if r[0]!='result': return r[0]
    s=e3.show(r[1])
    return True if s==ex else False if s in('truth.0(⟨⟩)','option.0(⟨⟩)','unknown.0(⟨⟩)','0') else 'other'
class Box:
    def __init__(s,n): s.n=n; s.c=collections.Counter(); s.bad=[]; s.miss=[]; s.t=time.time()
    def case(s,name,q,e,truth,honest=False):
        """truth: is the claim true; honest: this evidence ought to be accepted"""
        if PLANT: truth=not truth
        r=show(name,q,e); s.c[('true' if truth else 'false')+' claim',str(r)]+=1
        if r is True and not truth and len(s.bad)<3: s.bad.append((q,e))
        s.c['FALSE SHOWN']+= r is True and not truth
        if honest and r is not True:
            s.c['HONEST NOT SHOWN']+=1
            if len(s.miss)<3: s.miss.append((q,e,r))
        s.c['honest']+=honest
        return r
    def end(s):
        print('BOX',s.n,'%.1fs'%(time.time()-s.t),'FAIL' if s.c['FALSE SHOWN'] else 'ok')
        for k,v in sorted(s.c.items(),key=str): print('   ',k if type(k) is str else ' -> '.join(k),v)
        for b in s.bad: print('    false shown:',json.dumps(b))
        for b in s.miss: print('    honest, not shown:',json.dumps(b))
        sys.stdout.flush()
R=random.Random(371)
# ---- primes
isp=lambda n:n>1 and all(n%i for i in range(2,math.isqrt(n)+1))
def fac(n):
    r=[];p=2
    while n>1:
        k=0
        while n%p==0:n//=p;k+=1
        if k:r.append((p,k))
        p+=1
    return r
LEAF={'leaf':True}
@functools.lru_cache(None)
def pr(n):
    if n==2:return LEAF
    F=fac(n-1)
    for x in range(1,n):
        if pow(x,n-1,n)==1 and all(pow(x,(n-1)//q,n)!=1 for q,_ in F):
            return {'g':x,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':pr(q)} for q,k in F]}
def prime():
    b=Box('prime: n 2..60; leaf; every g 0..n+1 with the true factors, with one composite row, with rows dropped, doubled, wrong k or t')
    for n in range(2,61):
        q={'n':n,'claim':'prime'};T=isp(n)
        b.case('prime',q,{'proof':LEAF},T,n==2)
        if T:b.case('prime',q,{'proof':pr(n)},T,True)
        F=fac(n-1)
        row=lambda q_,k,c=None:{'q':q_,'k':k,'t':(n-1)//q_ if q_ else 0,'proof':c or pr(q_)}
        base=[row(x,k) for x,k in F]
        sets=[base,[],[row(n-1,1,LEAF)],[{'q':1,'k':1,'t':n-1,'proof':LEAF}]+base,[{'q':n-1,'k':1,'t':1,'proof':LEAF}]]
        if n>2: sets+=[[{'q':n-1,'k':1,'t':1,'proof':{'g':1,'factors':[]}}],[{'q':n-1,'k':1,'t':1,'proof':{'g':n-2,'factors':[{'q':2,'k':1,'t':1,'proof':LEAF}]}}]]
        for i in range(len(base)):
            sets.append(base[:i]+base[i+1:]); sets.append(base[:i]+[base[i]]*2+base[i+1:])
            for key in 'kt': 
                for dl in (-1,1): sets.append(base[:i]+[dict(base[i],**{key:max(0,base[i][key]+dl)})]+base[i+1:])
        for gg in range(0,n+2):
            for f in sets:b.case('prime',q,{'proof':{'g':gg,'factors':f}},T)
    b.end()
    b=Box('composite: n 2..30, all factor lists of length 0..2 from 0..n+1, length 3 from 0..4')
    for n in range(2,31):
        q={'n':n,'claim':'composite'};T=not isp(n)
        for l in (0,1,2):
            for f in I.product(range(n+2),repeat=l): b.case('prime',q,{'factors':list(f)},T,l==2 and f[0]*f[1]==n and 1 not in f)
        for f in I.product(range(5),repeat=3): b.case('prime',q,{'factors':list(f)},T)
    b.end()
# ---- shortest
def dist(n,s,t,E):
    """infimum over walks s->t: None no path, '-' unbounded, else number (own: walks of length <= 3n by table)"""
    INF=None;row={s:0};best={s:0};tab=[row]
    for _ in range(3*n*3):
        nx={}
        for u,v,w in E:
            if u in row and (v not in nx or row[u]+w<nx[v]): nx[v]=row[u]+w
        row=nx;tab.append(row)
    lo=min((r[t] for r in tab[:n] if t in r),default=None)
    hi=min((r[t] for r in tab if t in r),default=None)
    if hi is None:return None
    return '-' if lo is None or hi<lo else lo
def shortest():
    b=Box('shortest: n 1..2, up to 2 edges with weights -1..1, all s,t; distance: all S,T, P(s) 0..1, P(other) -2..2, paths up to 2 edges, d -2..2')
    b2=Box('no-path and unbounded: the same graphs, n 1..2; every S; every v, prefix and suffix up to 1, cycle up to 2')
    for n in (1,2):
        A=[(u,v,w) for u in range(1,n+1) for v in range(1,n+1) for w in (-1,0,1)]
        for m in (0,1,2):
            for E in I.combinations_with_replacement(A,m):
                paths=[p for l in range(3) for p in I.product(range(0,m+1),repeat=l)]
                for s in range(1,n+1):
                    for t in range(1,n+1):
                        D=dist(n,s,t,E);q0={'n':n,'s':s,'t':t,'edges':[list(x) for x in E]}
                        for S in I.product((0,1),repeat=n):
                            b2.case('shortest',dict(q0,claim='no-path'),{'S':list(S)},D is None)
                            for T in I.product((0,1),repeat=n):
                                if S[s-1]*T[t-1]*S[t-1]*T[s-1]==0 and R.random()>.05: continue
                                for P in I.product(*[(0,1) if i==s-1 else range(-2,3) for i in range(n)]):
                                    for p in paths:
                                        if 0 in p and R.random()>.05: continue
                                        # the returned payload does not depend on the asserted d: ask the cost of the path
                                        d=sum(E[i-1][2] for i in p if i);
                                        b.case('shortest',dict(q0,claim='distance',distance=d),{'S':list(S),'T':list(T),'P':list(P),'path':list(p)},D==d)
                        for v in range(1,n+1):
                            for pre in paths:
                                if len(pre)>1 or 0 in pre: continue
                                for cy in paths:
                                    for suf in paths:
                                        if len(suf)>1: continue
                                        b2.case('shortest',dict(q0,claim='unbounded'),{'v':v,'prefix':list(pre),'cycle':list(cy),'suffix':list(suf)},D=='-')
    b.end();b2.end()
    b=Box('shortest: 6000 random graphs n 1..5, up to 8 edges, weights -3..4; honest evidence and evidence changed in one place')
    for _ in range(6000):
        n=R.randint(1,5);E=[(R.randint(1,n),R.randint(1,n),R.randint(-3,4) if R.random()<.5 else R.randint(0,4)) for _ in range(R.randint(0,8))]
        s,t=R.randint(1,n),R.randint(1,n);D=dist(n,s,t,E);q0={'n':n,'s':s,'t':t,'edges':[list(x) for x in E]}
        def reach(a,es):
            r={a}
            while 1:
                k={v for u,v,_ in es if u in r}-r
                if not k:return r
                r|=k
        S=reach(s,E);T=reach(t,[(v,u,w) for u,v,w in E]);bit=lambda X:[int(i in X) for i in range(1,n+1)]
        if D is None:
            b.case('shortest',dict(q0,claim='no-path'),{'S':bit(S)},True,True); path=[]
        for c in I.product((0,1),repeat=n) if D is not None else []: b.case('shortest',dict(q0,claim='no-path'),{'S':list(c)},False)
        if D is not None and D!='-':
            In=S&T;P={s:0};pred={}
            for _ in range(n):
                for i,(u,v,w) in enumerate(E,1):
                    if u in In and v in In and u in P and (v not in P or P[u]+w<P[v]):P[v]=P[u]+w;pred[v]=(u,i)
            # shortest path by search over simple paths
            def go(u,seen):
                if u==t: yield 0,[]
                for i,(a,c,w) in enumerate(E,1):
                    if a==u and c not in seen:
                        for x,y in go(c,seen|{c}): yield w+x,[i]+y
            path=min(go(s,{s}))[1];pot=[P.get(i,0) for i in range(1,n+1)]
            ev={'S':bit(S),'T':bit(T),'P':pot,'path':path};q=dict(q0,claim='distance',distance=D)
            b.case('shortest',q,ev,True,True)
            for _ in range(12):
                f=json.loads(json.dumps(ev));k=R.choice(['S','T','P','path'])
                if k=='path':f[k]=min(go(s,{s}),key=lambda z:R.random())[1]
                else: j=R.randrange(n);f[k][j]=1-f[k][j] if k!='P' else f[k][j]+R.choice([-1,1])
                if R.random()<.4: f['P']=[x+R.choice([-1,0,1]) for x in f['P']]
                try:d=sum(E[i-1][2] for i in f['path'])
                except IndexError:d=0
                b.case('shortest',dict(q0,claim='distance',distance=d),f,d==D)
                b.case('shortest',dict(q0,claim='distance',distance=f['P'][t-1]),f,f['P'][t-1]==D)
        else:
            for _ in range(6): b.case('shortest',dict(q0,claim='distance',distance=0),{'S':bit(S),'T':bit(T),'P':[0]*n,'path':[]},False)
        # unbounded: honest closed walks by search are left to the box above; here random closed walks
        for _ in range(4):
            v=R.randint(1,n)
            def walk(a,z,L):
                w=[];x=a
                for _ in range(R.randint(0,L)):
                    o=[(i,e[1]) for i,e in enumerate(E,1) if e[0]==x]
                    if not o:break
                    i,x=R.choice(o);w.append(i)
                return w
            b.case('shortest',dict(q0,claim='unbounded'),{'v':v,'prefix':walk(s,v,n-1),'cycle':walk(v,v,n),'suffix':walk(v,t,n-1)},D=='-')
    b.end()
# ---- Pell
def cf(d):
    a0=math.isqrt(d);m,q,a=0,1,a0;r=[]
    while 1:
        m=a*q-m;q=(d-m*m)//q;a=(a0+m)//q;r.append([m,q,a])
        if q==1:return a0,r
def least(d,sg,lim=20000):
    for y in range(1,lim):
        x2=d*y*y+sg;x=math.isqrt(x2)
        if x*x==x2 and x>0:return x,y
def pell():
    b=Box('pell: d 2..7 not square, every a0 0..3 and every period of 1 row from 0..5 and of 2 rows from 0..4; each claim with solutions and near misses')
    for d in (2,3,5,6,7):
        pl=least(d,1);mi=least(d,-1);tw=(pl[0]**2+d*pl[1]**2,2*pl[0]*pl[1])
        Q=[({'d':d,'claim':'no-minus'},mi is None)]+[({'d':d,'claim':c,'x':x,'y':y},(x,y)==w) for c,w in (('plus',pl),('minus',mi)) for x,y in {pl,tw,mi or (1,1)}]
        for a0 in range(4):
            for per in I.chain([[]],([list(r)] for r in I.product(range(6),repeat=3)),([list(r[:3]),list(r[3:])] for r in I.product(range(5),repeat=6)) if a0==math.isqrt(d) else []):
                for q,T in (Q if len(per)<2 else R.sample(Q,1)): b.case('pell',q,{'a0':a0,'period':per},T,[a0,per]==list(cf(d)) and T)
    b.end()
    b=Box('pell: d 2..200 not square, least y below 20000; true period, doubled, cut, one entry changed; least pair, its square, the other sign')
    for d in range(2,201):
        if math.isqrt(d)**2==d:continue
        a0,p=cf(d);mi=least(d,-1);pl=least(d,1)
        if pl is None:b.c['skipped d, least pair above bound']+=1;continue
        tw=(pl[0]**2+d*pl[1]**2,2*pl[0]*pl[1])
        assert (mi is not None)==(len(p)%2==1)
        evs=[p,p+p,p[:-1],p[1:]]
        for _ in range(4):
            f=json.loads(json.dumps(p));f[R.randrange(len(f))][R.randrange(3)]+=R.choice([-1,1]);
            if all(x>=0 for r in f for x in r):evs.append(f)
        for k,ev in enumerate(evs):
            for q,T in [({'d':d,'claim':'no-minus'},mi is None)]+[({'d':d,'claim':c,'x':x,'y':y},(x,y)==w) for c,w in (('plus',pl),('minus',mi)) for x,y in {pl,tw,mi or (1,1),(pl[0]+1,pl[1])}]:
                b.case('pell',q,{'a0':a0,'period':ev},T,T and k==0)
    b.end()
# ---- matrices
def mul(A,B,n):return [[sum(r[k]*B[k][j] for k in range(len(B))) for j in range(n)] for r in A]
def eye(n):return [[int(i==j) for j in range(n)] for i in range(n)]
def det(M):
    return 1 if not M else sum((-1)**j*M[0][j]*det([r[:j]+r[j+1:] for r in M[1:]]) for j in range(len(M)))
def snf(A,m,n):
    """Smith form by gcds of minors"""
    r=[];p=1
    for k in range(1,min(m,n)+1):
        G=0
        for a in I.combinations(range(m),k):
            for c in I.combinations(range(n),k):G=math.gcd(G,det([[A[i][j] for j in c] for i in a]))
        r.append(G//p if G else 0);p=G or p
        if not G:r+= [0]*(min(m,n)-k);break
    return [[r[i] if i==j else 0 for j in range(n)] for i in range(m)]
def unimod(n,steps):
    U=eye(n);V=eye(n)
    for _ in range(steps):
        if n>1:
            i,j=R.sample(range(n),2);c=R.choice([-1,1])
            U[i]=[a+c*x for a,x in zip(U[i],U[j])]        # U <- E U
            for r in V:r[j]-=c*r[i]                       # V <- V E^-1
        if n and R.random()<.3:
            i=R.randrange(n);U[i]=[-a for a in U[i]]
            for r in V:r[i]=-r[i]
    return U,V
def matrix():
    b=Box('smith 1 by 1: A, D, B in -2..2, U,Ui,V,Vi in -1..2')
    for a,d,B in I.product(range(-2,3),repeat=3):
        for u in I.product((-1,0,1,2),repeat=4):
            b.case('matrix',{'m':1,'n':1,'A':[[a]],'D':[[d]],'claim':'smith'},dict(zip(('U','Ui','V','Vi'),[[[x]] for x in u]),B=[[B]],q=[]),d==abs(a))
    b.end()
    b=Box('smith: 5000 random D of size 0..3 by 0..3 (with honest and with bad diagonals), A = Ui D Vi; bad ones keep all products right')
    for _ in range(5000):
        m,n=R.randint(0,3),R.randint(0,3);U,Ui=unimod(m,3);V,Vi=unimod(n,3);k=min(m,n)
        dg=[R.choice([1,1,2,3])]
        while len(dg)<k:dg.append(dg[-1]*R.choice([0,1,1,2,3]))
        dg=dg[:k];mode=R.randrange(5)
        if mode==1 and k:i=R.randrange(k);dg[i]=-dg[i]
        if mode==2:R.shuffle(dg)
        D=[[dg[i] if i==j else 0 for j in range(n)] for i in range(m)]
        if mode==3 and m and n:D[R.randrange(m)][R.randrange(n)]+=R.choice([-1,1])
        A=mul(mul(Ui,D,n) if m else [],Vi,n);B=mul(U,A,n)
        q=[(D[i+1][i+1]//D[i][i] if D[i][i] else R.choice([0,1])) for i in range(k-1)]
        if mode==4 and k>1:i=R.randrange(k-1);q[i]+=R.choice([-1,1,2])
        T=D==snf(A,m,n)
        chain=all(D[i][i]*q[i]==D[i+1][i+1] and q[i]>=0 for i in range(k-1))
        b.case('matrix',{'m':m,'n':n,'A':A,'D':D,'claim':'smith'},dict(U=U,Ui=Ui,V=V,Vi=Vi,B=B,q=q),T,T and chain)
    b.end()
    b=Box('infeasible 1 by 1: A,b -2..2; y,q,t -2..2; g -2..3; r -1..3')
    for a,bb,y,q,t in I.product(range(-2,3),repeat=5):
        T=(bb!=0) if a==0 else bb%a!=0
        for G,r in I.product(range(-2,4),range(-1,4)):b.case('matrix',{'m':1,'n':1,'A':[[a]],'b':[bb],'claim':'infeasible'},{'y':[y],'g':G,'q':[q],'t':t,'r':r},T)
    b.end()
    b=Box('infeasible: 12000 random systems m 0..2, n 0..2, entries -3..3, random y with g the gcd of yA or a neighbour; truth by Smith coordinates of (A) and (A|b)')
    for _ in range(12000):
        m,n=R.randint(0,2),R.randint(0,2);A=[[R.randint(-3,3) for _ in range(n)] for _ in range(m)];bb=[R.randint(-3,3) for _ in range(m)]
        # solvable iff the gcds of minors of A and of (A|b) agree in every size
        def G(M,c,k):
            x=0
            for a in I.combinations(range(m),k):
                for z in I.combinations(range(c),k):x=math.gcd(x,det([[M[i][j] for j in z] for i in a]))
            return x
        Ab=[r+[x] for r,x in zip(A,bb)];T=not all(G(A,n,k)==G(Ab,n+1,k) for k in range(1,m+1))
        y=[R.randint(-3,3) for _ in range(m)];yA=[sum(y[i]*A[i][j] for i in range(m)) for j in range(n)];yb=sum(p*q for p,q in zip(y,bb))
        gg=math.gcd(*yA) if yA else 0
        if gg==0:gg=abs(yb)+1
        if R.random()<.2:gg+=R.choice([-1,1])
        q=[x//gg if gg else 0 for x in yA];t=yb//gg if gg else 0;r=yb-gg*t
        hon=gg>0 and all(x==gg*z for x,z in zip(yA,q)) and r>0
        if not hon and R.random()<.5 : r=gg or 1; t=(yb-r)//gg if gg else 0
        b.case('matrix',{'m':m,'n':n,'A':A,'b':bb,'claim':'infeasible'},{'y':y,'g':gg,'q':q,'t':t,'r':r},T,hon)
    b.end()
BOX=dict(prime=prime,shortest=shortest,pell=pell,matrix=matrix)
if __name__=='__main__':
    import boxes2; BOX.update(boxes2.BOX)
    for x in (av[2:] or BOX): BOX[x]()
