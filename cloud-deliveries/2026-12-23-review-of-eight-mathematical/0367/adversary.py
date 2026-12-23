"""(b) completeness and false claims. python3 adversary.py FOLDER TOOLS PART
   PART: complete | claims 0|1 | cheat [r: random forests] | mutate | torsion | random   ; seeds fixed; each part one process, bound printed when reached"""
from cheats import *
import time, collections
from collections import Counter
part=sys.argv[3]; T0=time.time(); LIM=float(os.environ.get('LIMIT','110')); P=prog()
tab=Counter(); bad=[]; mx=Counter()
def see(kind,x,W=3*10**7):
    r=P.run(x,W); a=accepted(r); k='accepted-'+verdict(x) if a else r[0]+('-none' if r[1]==NONE else '-zero' if r[1]==0 else '-?' if r[0]=='result' else '')
    tab[kind,k]+=1
    if a and r[1].v!=x[8]: tab[kind,'WRONG OUTPUT']+=1
    if a and not k.endswith('TRUE'): bad.append((kind,k,x))
    return a,r
def over(): 
    if time.time()-T0>LIM: print('CAPPED at',LIM,'s'); return True
def report():
    kinds=sorted({k for k,_ in tab}); cols=sorted({c for _,c in tab})
    for k in kinds: print(f'{k:32}',{c:tab[k,c] for c in cols if tab[k,c]})
    print('TOTAL',{c:sum(tab[k,c] for k in kinds) for c in cols},f'{time.time()-T0:.0f}s')
    for b in sorted(bad,key=lambda b:len(str(b[2])))[:5]: print('ACCEPTED, NOT TRUE',b)
def bound(x,r):
    """PRICE.md, checked on every accepted input; also N**3 constants actually seen"""
    N=max(1,x[0],len(x[1]),len(x[2]))
    def dig(y): return e3.bits(y) if type(y) is int else e3.bits(abs(iz(y))) if type(y) is Case else max([1]+[dig(q) for q in y])
    b=dig(x); H=2*b+N.bit_length()+12; S=4888; Fn=47; E=500*(N+1)**3*(H+3)*(S+1)**(Fn+2)
    assert r[4]<=E and r[2]<=30*(H+2)*E and r[3]<=(H+2)*E and r[2]<=30*(H+2)*r[4] and r[3]<=(H+2)*r[4]
    mx['W/E']=max(mx['W/E'],r[2]/r[4]); mx['E/((N+1)^3(H+3))']=max(mx['E/((N+1)^3(H+3))'],r[4]/((N+1)**3*(H+3)))
if part=='complete':   # every complex with at most 5 named points, steps and dense certificate
    rng=random.Random(1); seen=Counter()
    for n in range(6):
        for i,c in enumerate(all_complexes(n)):
            for how in ((0,1,2) if n<5 else (i%3,)):
                x=build(*c,rng=None if how==0 else rng,maxsteps=0 if how==2 else 99); assert x[8]==homology(*c)
                a,r=see(f'n={n} '+('steps','random forest, pivots, residual','no steps')[how],x); assert a,x; bound(x,r); seen[x[8]]+=1
            if over(): break
    print('groups',dict(seen)); print('price ratios',dict(mx))
if part=='claims':     # every claim in a box against every complex with at most 4 points
    for n in range(5):
        for i,c in enumerate(all_complexes(n)):
            if i%2!=int(sys.argv[4]): continue
            x=build(*c)
            for b0 in range(6):
                for b1 in range(5):
                    for b2 in range(3):
                        for t in ((),(1,),(2,),(0,)): see(f'n={n}',put(x,8,(b0,b1,b2,t)))
            if over(): break
if part=='cheat':      # consistent cheats for every complex with at most 4 points
    rng=random.Random(2)
    for n in range(5):
        for i,c in enumerate(all_complexes(n)):
            for k,x in cheats(*c,rng,limit=2 if n==4 else 6,F0=forest(c[0],c[1],rng) if sys.argv[4:] else None): see(k,x)
            if over(): print(n,i); break
if part=='mutate':
    rng=random.Random(3); N=named()
    base={k:build(*N[k]) for k in ('empty','point','two-points','segment','ring','filled-triangle')}
    base['filled-dense']=build(*N['filled-triangle'],maxsteps=0); base['hinge']=build(*cplx(4,[(0,1,2),(1,2,3)])); base['hinge-dense']=build(*cplx(4,[(0,1,2),(1,2,3)]),maxsteps=0)
    for k,x in base.items():
        s=singles(x)
        for p,y in s: see('single '+k,deep(x,p,y))
        allp=len(s)*(len(s)-1)//2
        if allp<12000: pairs=((s[i],s[j]) for i in range(len(s)) for j in range(i))
        else: pairs=(rng.sample(s,2) for _ in range(5000))
        m=0
        for (p,y),(q,w) in pairs:
            if p[:len(q)]==q or q[:len(p)]==p: continue
            m+=1; see('pair '+k,deep(deep(x,p,y),q,w))
        print(k,'singles',len(s),'pairs in all',allp,'run',m,'every pair' if allp<12000 else 'drawn')
        if over(): break
rng=random.Random(4)
if part=='torsion':
    m2,m3=moore(2),moore(3); tor=[('RP2',cplx(6,RP2)),('Klein',klein()),('Z/2 moore',cplx(m2[1],m2[0])),('Z/3',cplx(m3[1],m3[0])),('Z2+Z2',union((RP2,6),(RP2,6))),('RP2+points',union((RP2,6),([],3)))]
    for k,c in tor:
        for how in range(3): 
            x=build(*c,rng=rng); assert x[8]==homology(*c); a,r=see('true '+k,x,10**8); assert a; bound(x,r)
        if k in('RP2',):
            for q,y in cheats(*c,rng,limit=2): see(q,y)
            for y in (build(*c,maxsteps=8),):
                for q,w in residual(y): see(q,w)
        for q,cl in claims(x[8]): 
            if k in('RP2','Klein') or rng.random()<(.1 if k in('Z/3','Z2+Z2') else .3): see(q,put(x,8,cl))
        if over(): break
if part=='random':
    m=0
    while time.time()-T0<LIM:
        n=rng.randint(5,8); Q=list(combinations(range(n),3)); c=cplx(n,rng.sample(Q,rng.randint(0,min(len(Q),12))),rng.sample(list(combinations(range(n),2)),rng.randint(0,5)))
        x=build(*c,rng=rng); assert x[8]==homology(*c); a,r=see('true random n 5..8',x); assert a; bound(x,r); m+=1
        L=list(cheats(*c,rng,limit=1)); 
        for q,y in rng.sample(L,12): see(q,y)
    print('random complexes',m,'(time box, not a proof of anything beyond the count)','price ratios',dict(mx))
report()
