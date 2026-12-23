"""Exact prices on the reference evaluator: the author's 18 correct starts (page figures), n=16 families, 60 fresh certificates of my own; bound formula of PRICE-PROOF.md with my own block counts."""
from common import *;from indep import *;from t1_validate import norm;import loomrun,random,time
from collections import Counter
LOOPS={n for n,d in PROG['definitions'].items() if any(x[0]=='call' and x[1]==n for x in d['sites'].values())}
def K(g): return len(PROG['definitions'][g]['sites'])+sum(K(x[1]) for x in PROG['definitions'][g]['sites'].values() if x[0]=='call' and x[1] not in LOOPS)
B={g:K(g) for g in LOOPS|{'check'}}
auth=json.load(open(AUTH+'/BLOCKS.json'));print('blocks equal to author:',{k:B.get(k) for k in auth}==auth,'loops not in author list:',set(B)-set(auth))
b=lambda v:max(1,v.bit_length())
def width(x): return b(x) if type(x) is int else max(map(width,x),default=1)
def bound(v):
    n,G,mode,c=v;m=len(G);BB=max(width(v),b(2*n+2*m+12))+2
    E=1+B['check']+(m+1)*B['edgesValid']
    if mode==0:
        h=len(c[2]);r=len(set(comps(n,G)))
        E+=(n+1)*(B['forestRows']+B['forestLinks']+B['rotations']+B['euler'])+(m+1)*B['edgeDarts']+(2*m+n)*B['rotationPositions']+(h+1)*B['faces']+(2*m+h)*B['facePositions']+r*((n+1)*B['countV']+(m+1)*B['countE']+(h+1)*B['countF'])
    else:
        E+=(n+1)*(B['ownerRows']+B['ownerInverses'])+((5,6)[mode-1]+1)*B['branchLoop']+((10,9)[mode-1]+1)*B['paths']+(n+20)*B['pathSteps']
    return E*(5*BB+4+4*b(4*BB+4)),E*(BB+1),E
if __name__=='__main__':
    from t5_concrete import honest,simple_graphs
    e=Eng();rng=random.Random(8);c=Counter();t=time.time()
    pan=[json.loads(l) for l in open(WORK+'/arch/PREDICTIONS.jsonl')][:18]
    todo=[(r['key'],J(r['input']),(r['W'],r['C'],r['E'])) for r in pan]
    fresh=[]
    for i in range(60):
        n=rng.randrange(1,9);m=rng.randrange(0,11);E=[(rng.randrange(n),rng.randrange(n)) for _ in range(m)]
        v=ksearch(n,E) if n>6 and not minorplanar(simple(n,E)) else honest(n,E)[0]; fresh.append(('fresh',v,None))
    for k,v,w in todo+fresh:
        r=e.run(v);x=loomrun.run(doc(v));good=x['status']=='return' and x['result']==norm(r['out']) and x['paid']==[r['W'],r['C']] and x['commits']==r['E'] and (w is None or w==(r['W'],r['C'],r['E'])) and bool(ok(r))
        # one unit less work must stop
        y=loomrun.run(doc(v,W=r['W']-1)); z=loomrun.run(doc(v,W=r['W'],Cg=r['C']))
        c['author' if w else 'fresh','exact' if good else 'DIFF','W-1 ->'+y['status'],'exact grant ->'+z['status']]+=1
    print(c,round(time.time()-t))
    n=0;mx=0
    for k in range(6):
        for E in simple_graphs(k):
            v=honest(k,E)[0];r=e.run(v);bb=bound(v);n+=1;assert r['W']<=bb[0] and r['C']<=bb[1] and r['E']<=bb[2];mx=max(mx,r['W']/bb[0])
    for _ in range(400):
        k=rng.randrange(1,7);v=honest(k,[(rng.randrange(k),rng.randrange(k)) for _ in range(rng.randrange(0,12))])[0];r=e.run(v);bb=bound(v);n+=1;assert r['W']<=bb[0] and r['C']<=bb[1] and r['E']<=bb[2];mx=max(mx,r['W']/bb[0])
    print('bound holds on',n,'accepted certificates; largest W/bound',round(mx,3))
