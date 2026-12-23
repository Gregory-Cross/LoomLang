"""usage: second.py DELIVERY JUDGED.jsonl OUT.jsonl. Second search, only for damaged programs without a difference so far.
1 all of them: certificates with a factor split into equal rows, unordered rows, one exponent too large (primes < 80, all orders of up to 4 rows).
2 those where helpers.py finds a wrong number and no short argument helps (named below): every n < NMAX, every g < n, true rows."""
import json,sys,itertools,time,collections
from interp import *;from quick import *;import faults,corpus,spec
from corpus import CL,NODE,rows
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));J=[json.loads(l) for l in open(sys.argv[2])];t0=time.time()
def one():
    for n in range(3,80):
        if not spec.is_prime(n): continue
        c=spec.cert(n).v;g,r=c;S=set()
        sp=[x for q,e,t,ch in r for x in [(q,1,t,ch)]*e]
        if len(sp)<=4: S|=set(itertools.permutations(sp))
        S|=set(itertools.permutations(r))
        for i,(q,e,t,ch) in enumerate(r):
            for f in(1,2,3): S.add(r[:i]+((q,e+f,t,ch),)+r[i+1:]);S.add(r[:i]+((q,e+f,t,ch),(q,e,t,ch))+r[i+1:])
            S.add(r[:i]+((q,e,t,ch),)+r[i:]);S.add(r[:i]+r[i+1:])
        for x in S: yield n,CL(0,NODE(g,x))
q=Quick(p);O=[(x,label(q.run(x)[0])) for x in one()];assert all(a==corpus.expected(x) for x,a in O)
print('set 1:',len(O),collections.Counter(a for _,a in O))
HARD={('addmod','s9','zero := two'),('mmul','s58','b := zero'),('mmul','s58','b := two'),('mmul','s58','b := sub(b,1)'),('mmul','s58','b := n'),('mmul','s60','zero := three'),('mmul','s60','zero := four'),('mmul','s12','zero := one'),('mmul','s3','a := sub(a,1)'),('mmul','s58','b := add(b,1)'),('mmul','s60','zero := two')}
W={tuple(j[:4]) for j in J if j[4]=='none'};out=open(sys.argv[3],'w');c=collections.Counter()
for d,s,k,t,df in faults.faults(p):
    if (d,s,k,t) not in W: continue
    m=q.damaged(d,df);c['damaged programs']+=1
    f=[(x,e,label(m.run(x,40000)[0])) for x,e in O] if d in('rows','prod','prime','mul') else []
    f=[y for y in f if y[1]!=y[2]]
    if (d,s,t) in HARD:
        c['hard']+=1;t1=time.time();done='all'
        for n in range(4,320):
            r=rows(n)
            for g in range(2,n):
                x=(n,CL(0,NODE(g,r)));a=label(m.run(x,40000)[0])
                if a!=corpus.expected(x): f.append((x,corpus.expected(x),a))
            if any(not corpus.truth(x,a) for x,_,a in f): break
            if time.time()-t1>25: done=f'capped at n={n}';break
        print(d,s,t,'| searched',done,'| differences',len(f),flush=True)
    if f:
        f.sort(key=lambda y:(corpus.truth(y[0],y[2]),len(json.dumps(corpus.js(y[0])))));x,e,a=f[0]
        z='unsound' if not corpus.truth(x,a) else 'incomplete' if e!='refused' else 'loose'
        c[z]+=1;out.write(json.dumps([d,s,k,t,z,{},{z:[json.dumps(corpus.js(x),separators=(',',':')),e,a]}])+'\n');print(z,d,s,k,t,json.dumps(corpus.js(x),separators=(',',':'))[:300])
print(dict(c),'s',round(time.time()-t0,1))
