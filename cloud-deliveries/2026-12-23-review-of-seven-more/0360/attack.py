"""Soundness attack on the real PROGRAM.json. usage: attack.py AUTHOR_DIR part"""
import sys,json,random,collections,itertools,time
from graphrun import *;from oracle import *
def paths(v,p=()):
    r=[p]
    if type(v) is tuple:
        for i,x in enumerate(v): r+=paths(x,p+(i,))
    elif type(v) is Case: r+=paths(v.v,p+('v',))
    return r
def put(v,p,x):
    if not p: return x
    if p[0]=='v': return Case(v.n,v.j,put(v.v,p[1:],x))
    return tuple(put(y,p[1:],x) if i==p[0] else y for i,y in enumerate(v))
def unl(v):
    r=[]
    while v!=():
        if type(v) is not tuple or len(v)!=2: return None
        r.append(v[0]);v=v[1]
    return r
def unz(v):
    l=unl(v)
    if l is None or any(type(c) is not Case or c.n!='zrow' or c.j>1 or type(c.v) is not int for c in l): return None
    return tuple(c.v if c.j==0 else -c.v-1 for c in l)
def decode(x):
    """strict reading of any value as a certificate; None if it is not one"""
    if type(x) is not tuple or len(x)!=2: return None
    f=unz(x[0]);c=x[1]
    if f is None or type(c) is not Case or c.n!='claim': return None
    if c.j==0:
        if type(c.v) is not tuple or len(c.v)!=2: return None
        a,b=map(unz,c.v);return None if a is None or b is None else (f,'fac',a,b)
    if c.j==1:
        return (f,'eis',*c.v) if type(c.v) is tuple and len(c.v)==2 and all(type(y) is int for y in c.v) else None
    rows=unl(c.v)
    if rows is None: return None
    out=[]
    for r in rows:
        if type(r) is not tuple or len(r)!=2 or type(r[0]) is not int: return None
        fs=unl(r[1])
        if fs is None: return None
        gs=[unl(g) for g in fs]
        if any(g is None or any(type(c) is not int for c in g) for g in gs): return None
        out.append((r[0],[tuple(g) for g in gs]))
    return (f,'mod',out)
tagof=lambda r:r.j if type(r) is Case and r.n=='answer' else None
def expect(v):
    d=decode(v);return None if d is None else valid(*d)
def box(deg,m):
    for d in range(1,deg+1):
        for t in itertools.product(range(-m,m+1),repeat=d): yield t+(1,)
if __name__=='__main__':
    doc=json.load(open(sys.argv[1]+'/PROGRAM.json'));go=compile_fast(doc);N=collections.Counter();t0=time.time()
    truth={}
    def irr(f):
        if f not in truth: truth[f]=irreducible(f)
        return truth[f]
    def test(cls,f,kind,*a,want=0):
        v=cert(f,kind,*a);r=go(v);g=tagof(r);w=valid(f,kind,*a)
        assert g==w,('MISMATCH',cls,f,kind,a,r,w)
        # the claim itself against Kronecker
        if monic(f):
            if g in(1,2): assert irr(tuple(f)),('FALSE CLAIM ACCEPTED',f,kind,a)
            if g==0: assert not irr(tuple(f)),('FALSE CLAIM ACCEPTED',f,kind,a)
        N[cls,'accept' if g is not None else 'refuse','noend' if r=='NOEND' else show(r)]+=1
        if monic(f) and kind!='fac' and not irr(tuple(f)): N[cls,'false irreducibility claims on reducible f']+=1
    part=sys.argv[2]
    if part=='box':
        F=list(box(4,2))
        for f in F:
            for p in range(12):
                for s in range(4): test('eis box',f,'eis',p,s)
        S=[t for n in range(4) for t in itertools.product(range(-2,3),repeat=n)]
        for a in S:
            for b in S:
                q=mul(a,b);test('fac exact product (any a,b)',q,'fac',a,b)
                if q: test('fac product changed',(q[0]+1,)+q[1:],'fac',a,b)
        S2=[t for n in range(3) for t in itertools.product(range(-2,3),repeat=n)]
        for f in box(2,2):
            for a in S2:
                for b in S2: test('fac deg<=2 all pairs',f,'fac',a,b)
        for f in F:
            g=factor2(f)
            if g: test('fac every reducible f gets one',f,'fac',*g)
        for f in F: test('mod no rows',f,'mod',[])
    elif part=='mod':   # every ordered list of monic factors of total degree n, p=2 and 3
        def lists(p,n):
            if n==0: yield ();return
            for d in range(1,n+1):
                for g in monics(p,d):
                    for r in lists(p,n-d): yield (g,)+r
        for f in box(4,2):
            for p in((2,3) if len(f)<5 else (2,)):
                for L in lists(p,len(f)-1): test(f'mod p={p}, all monic factor lists of right degree',f,'mod',[(p,L)])
        M={}
        for L in lists(3,4):
            q=(1,)
            for g in L: q=mul(q,g,3)
            M.setdefault(q,[]).append(L)
        for f in box(4,2):          # degree 4, p=3: all lists of right degree with the right product
            if len(f)==5:
                for L in M[tuple(c%3 for c in f)]: test('mod p=3 degree 4, all lists with the right product',f,'mod',[(3,L)])
    elif part=='rows':
        def merges(fs):  # coarser lists: join factors in every way
            seen=set()
            def rec(i,groups,p):
                if i==len(fs): seen.add(tuple(sorted(groups)));return
                rec(i+1,groups+[fs[i]],p)
                for j in range(len(groups)): rec(i+1,groups[:j]+[mul(groups[j],fs[i],p)]+groups[j+1:],p)
            return rec,seen
        none=[];irrn=0
        for f in box(4,2):
            fr={p:factor_mod(p,tuple(c%p for c in f)) for p in(2,3,5,7)}
            for m in range(1,16):
                R=[(p,fr[p]) for i,p in enumerate((2,3,5,7)) if m>>i&1];test('mod true rows, all 15 prime sets',f,'mod',R)
            for p in(5,7):
                rec,seen=merges(fr[p]);rec(0,[],p)
                for L in seen: test(f'mod p={p}, all joinings of the true factors',f,'mod',[(p,L)])
            if irr(f):
                irrn+=1
                if not best(f): none.append(f)
        print('irreducible in box',irrn,'without any certificate',len(none),none)
    elif part=='random':
        R=random.Random(int(sys.argv[3]));end=time.time()+float(sys.argv[4])
        rp=lambda d,B:tuple(R.randint(-B,B) for _ in range(d))+(1,)
        while time.time()<end:
            n=R.randint(2,6);B=R.choice([1,3,10,100,10**4])
            if R.random()<.6:
                k=R.randint(1,n-1);a,b=rp(k,B),rp(n-k,B);f=mul(a,b);truth[f]=False;test('random fac',f,'fac',a,b);test('random fac swapped/changed',f,'fac',b,a[:-1]+(R.choice([1,-1,2]),))
            else: f=rp(n,min(B,30))
            for s in(0,1): test('random eis',f,'eis',R.choice([2,3,5,7]),s)
            ps=R.sample([2,3,5,7],R.randint(1,3));rows=[(p,list(factor_mod(p,tuple(c%p for c in f)))) for p in ps]
            test('random mod true rows',f,'mod',rows)
            # adversarial changes
            q=[(p,list(L)) for p,L in rows];i=R.randrange(len(q));p,L=q[i];op=R.randrange(9)
            if op==0: q[i]=(p,[tuple(c%p for c in f)])
            elif op==1: L.append((1,))
            elif op==2: j=R.randrange(len(L));g=L[j];L[j]=(g[0]+p,)+g[1:]
            elif op==3: L.append(L[0])
            elif op==4: L.pop()
            elif op==5: q[i]=(R.choice([0,1,4,6,9,11]),L)
            elif op==6: j=R.randrange(len(L));L[j]=L[j]+(0,)
            elif op==7:
                if len(L)>1: g=mul(L[0],L[1],p);q[i]=(p,[g]+L[2:])
            else: L[0]=tuple((c*(p-1))%p for c in L[0]);L[-1]=tuple((c*(p-1))%p for c in L[-1])
            test(f'random mod changed op{op}',f,'mod',q)
        print('seed',sys.argv[3],'different polynomials',len(truth))
    elif part=='large':
        R=random.Random(361)
        for i in range(400):
            B=2**R.choice([31,64,65,200]);a,b=(tuple(R.randint(-B,B) for _ in range(R.randint(1,6)))+(1,) for _ in 'ab');f=mul(a,b);truth[f]=False
            test('large fac',f,'fac',a,b);test('large fac +-1',f[:1]+(f[1]+R.choice([1,-1]),)+f[2:],'fac',a,b) if valid(f[:1]+(f[1]+1,)+f[2:],'fac',a,b) is None else 0
            p=R.choice([2,3,5,7]);n=R.randint(1,12);g=tuple(p*R.randint(-B,B) for _ in range(n))+(1,)
            for q in(2,3,5,7):
                w=valid(g,'eis',q,0);v=tagof(go(cert(g,'eis',q,0)));assert v==w;N['large eis',str(w)]+=1
            if len(f)<=7:
                for q in(2,3,5,7): test('large mod, whole f claimed irreducible',f,'mod',[(q,[tuple(c%q for c in f)])])
    elif part=='kinds':
        junk=[0,1,2,3,7,(),(0,),(0,()),(1,()),(0,0,0),NONE,ORD[1],Case('truth',1,()),zr(0),zr(-1),zr(1),Case('zrow',0,()),Case('zrow',1,NONE),Case('claim',0,()),Case('claim',2,()),Case('claim',1,(2,0)),Case('answer',2,())]
        base=[((-1,0,1),'fac',(-1,1),(1,1)),((2,0,1),'eis',2,0),((1,0,0,0,1),'eis',2,1),((1,1,1),'mod',[(2,[(1,1,1)])]),((1,0,5,3,1),'mod',[(2,[(1,1),(1,1,0,1)]),(3,[(1,0,1),(1,0,1)])]),((0,1),'mod',[(2,[(0,1)])]),((-1,0,1),'eis',2,0),((-1,0,1),'mod',[(2,[(1,0,1)])]),((-1,0,1),'mod',[(3,[(1,1),(2,1)])])]
        for b in base:
            v=cert(*b)
            for p in paths(v):
                for x in junk:
                    m=put(v,p,x);r=go(m,300000);g=tagof(r);w=expect(m);assert g==w,(b,p,x,r,w)
                    if g in(1,2): assert irr(decode(m)[0])
                    N['kinds',('accept, still a true certificate' if g is not None else 'refuse '+show(r) if r!='NOEND' else 'no end')]+=1
                    if r=='NOEND': print('NOEND',b,p,x)
        for b in base:   # tuples with one field more or fewer
            v=cert(*b)
            for p in paths(v):
                x=v
                for q in p: x=x.v if q=='v' else x[q]
                if type(x) is tuple and x:
                    for m in(put(v,p,x+(0,)),put(v,p,x+((),)),put(v,p,x[:-1])):
                        r=go(m,300000);w=expect(m);assert tagof(r)==w,(b,p,m,r,w);N['field count changed','accept' if w is not None else 'refuse '+show(r)]+=1
    for k,c in sorted(N.items(),key=str): print(c,*k)
    print('total',sum(c for k,c in N.items() if 'false irr' not in str(k)),'seconds',round(time.time()-t0))
