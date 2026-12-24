"""The two visitors' trip checkers against the definition, on 300 claims drawn here. usage: tours.py EVALUATOR START..."""
import json,random,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
EV=sys.argv[1]
def put(d,v):
    pool={k:x for k,x in d['pool'].items()}
    def full(k):
        x=pool[k];return x if type(x) is int else (x[0],)+(tuple(map(full,x[1])),) if x[0]=='tuple' else ('case',*x[1:4],full(x[4]))
    by={full(k):k for k in pool}
    def add(x):
        f=x if type(x) is int else None
        if f is None:
            ks=[add(y) for y in x];f=('tuple',tuple(full(k) for k in ks))
        if f not in by:k='mine%d'%len(pool);pool[k]=x if type(x) is int else ['tuple',ks];by[f]=k
        return by[f]
    return {**d,'pool':pool,'admissions':{d['offered'][0]:add(v)},'grant':{'W':10**8,'C':10**8}}
r=random.Random(9);J=[]
for i in range(300):
    n=r.randint(1,6);D=[[0 if a==b else r.randint(1,9) for b in range(n)] for a in range(n)];t=list(range(n));r.shuffle(t);k=r.randrange(7)
    if k==1 and n>1:t[r.randrange(n)]=r.randrange(n)
    if k==2:t.pop()
    if k==3:t.append(r.randrange(n))
    if k==4:t[r.randrange(len(t))]=r.choice((n,n+1,10**20,2**70))
    if k==5:t[r.randrange(len(t))]=r.choice(([],[0],[[0]]))
    good=len(t)==n and all(type(x) is int for x in t) and sorted(t)==list(range(n));L=sum(D[t[a]][t[(a+1)%n]] for a in range(n)) if good else r.randint(0,60)
    lim=max(0,L+r.choice((0,0,-1,1,5)));J.append((D,lim,t,good and L<=lim))
for f in sys.argv[2:]:
    d=json.load(open(f))
    def one(j):
        b=json.dumps(put(d,list(j[:3]))).encode();p=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
        return j[3],str(json.loads(p.stdout.splitlines()[-1])['projection'].get('result',p.stdout[-80:]))
    c={}
    with ThreadPoolExecutor(4) as q:
        for x in q.map(one,J):c[x]=c.get(x,0)+1
    print(f.split('/')[-4]+' '+f.split('/')[-1],{f'claim {k[0]}, answer {k[1]}':v for k,v in sorted(c.items())})
