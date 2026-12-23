"""False claims against all twelve delivered graphs. The verdict of truth.py is compared with the graph's answer."""
from truth import *
import random,collections,multiprocessing as mp,copy
def job(f):
    rng=random.Random('0368'+str(f)); g=graph(f); p=runner(g); T=Truth(f); v=tuple(valid(f)); cnt=collections.Counter(); wrong=[]
    def go(kind,a):
        a=tuple(a) if type(a) is list else a; r=p.run(a); w=T.why(a); acc=r[0]=='result' and r[1]==1
        ans=show(r[1]) if r[0]=='result' else r[0]
        cnt[kind,w,ans]+=1
        if acc!=(w=='true'): cnt['ACCEPTED FALSE' if acc else 'true but refused']+=1; (wrong.append((kind,a)) if acc else None)
    ps=3+2*T.nd; qs=ps+2*T.nb; L=len(v)
    go('valid',v)
    # box 1: all D lanes 0..2 and the first numerator pair 0..5 (three D coefficients: D lanes 0..1 and pair 0..3)
    hd,hn=(2,5) if T.nd<3 else (1,3)
    for d in itertools.product(range(hd+1),repeat=2*T.nd):
        for x in itertools.product(range(hn+1),repeat=2): go('box D x P0',list(v[:3])+list(d)+list(x)+list(v[ps+2:]))
    # box 2: all numerator lanes
    if T.nb==3:
        for x in itertools.product(range(4),repeat=6): go('box P (3 pairs, 0..3)',list(v[:ps])+list(x)+list(v[qs:]))
    # box 3: right side: every pair j alone 0..3, every two pairs 0..1, and late false: right up to x=j-1
    if T.norm:
        for j in range(f[2]+1):
            for x in itertools.product(range(4),repeat=2): a=list(v); a[qs+2*j:qs+2*j+2]=x; go('box Q alone',a)
            for i in range(j):
                for x in itertools.product(range(2),repeat=4): a=list(v); a[qs+2*i:qs+2*i+2]=x[:2]; a[qs+2*j:qs+2*j+2]=x[2:]; go('box Q two',a)
    # tag and base
    for t in itertools.product(range(10),range(4),range(4)): go('tag and base',list(t)+list(v[3:]))
    # certificates that are right at small rows and wrong later: P + c * basis combination vanishing at small N,k
    if f[1]>=2:
        E=monos(2,f[1])
        for a0 in range(1,8):
            w=N-a0
            q=w*(K-a0) if f[1]==2 else w*(N-a0-1)*(K-1)
            for s in (-3,-1,1,2):
                c=[x+s*q.d.get((e[0],e[1],0,0),0) for x,e in zip([-1]+[0]*(len(E)-1),E)]
                go('late false P',list(v[:ps])+[y for x in c for y in (max(x,0),max(-x,0))]+list(v[qs:]))
    # drawn
    for _ in range(2500):
        a=list(v); hi=rng.choice([1,3,8,2**40,2**200])
        for i in rng.sample(range(L),rng.randint(1,4)): a[i]=rng.choice([a[i]+1,max(a[i]-1,0),rng.randint(0,hi)])
        if rng.random()<.5:
            i=rng.randrange(3,L,2); u=rng.randint(0,hi); a[i]+=u; a[i+1]+=u
        go('drawn',a)
    for _ in range(300):
        a=list(v)
        for i in range(3,L,2): u=rng.randint(0,2**rng.randint(0,300)); a[i]+=u; a[i+1]+=u
        go('drawn padded true',a)
    # kinds
    KN=[NONE,(),(0,),(1,),Case('order',1,()),Case('order',1,1),Case('truth',1,()),Case('option',1,1)]
    for i in range(L):
        for x in KN: a=list(v); a[i]=x; go('one wrong kind',a)
        for x in KN[:2]: a=list(v); j=3+((i-3)^1) if i>2 else i; a[i]=a[j]=x; go('both lanes of a pair wrong',a)
    for x in KN: go('all lanes wrong',[x]*L)
    for x in KN+[0,1,L,Case('option',1,v),(v,)]: go('whole input wrong',x)
    for n in range(L): go('short',v[:n])
    for x in (0,1,NONE,()):
        for n in (1,2,3,2*L): go('long',v+(x,)*n)
    for h in FAM+PRICE:
        if h!=f: go('certificate of another graph',valid(h))
    return f,cnt,wrong
if __name__=='__main__':
    tot=collections.Counter(); by=collections.Counter(); W=0
    with mp.Pool(2) as pool:
        for f,c,w in pool.imap(job,FAM+PRICE):
            W+=len(w); print(*f,'runs',sum(v for k,v in c.items() if type(k) is tuple),'accepted',sum(v for k,v in c.items() if type(k) is tuple and k[2]=='1'),'false accepted',c['ACCEPTED FALSE'],'true refused',c['true but refused'],w[:1],flush=True)
            for k,v in c.items(): 
                if type(k) is tuple: by[k[0],k[1],k[2]]+=v
    for k,v in sorted(by.items()): print(v,*k,sep=' | ')
    print('false accepted in all',W,'of',sum(by.values()))
