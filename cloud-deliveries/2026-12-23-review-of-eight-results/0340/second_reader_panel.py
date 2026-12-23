# Second reader: every partition and every permutation for n<=4, plus wrong shapes. Arguments: evaluator, folder of the 0340 delivery.
import json,subprocess,sys
from collections import Counter
from itertools import permutations
EV,D=sys.argv[1:]; T=json.load(open(D+'/examples/checker-P0001.start.json'))
def ask(x):
    d=json.loads(json.dumps(T)); pool={k:v for k,v in d['pool'].items() if k[0]!='t'}; memo={json.dumps(v):k for k,v in pool.items()}
    def put(v):
        e=v if isinstance(v,int) else ['tuple',[put(a) for a in v]]
        k=json.dumps(e)
        if k not in memo: memo[k]='x%d'%len(memo); pool[memo[k]]=e
        return memo[k]
    d['admissions']={'h':put(x)}; d['pool']=pool; b=json.dumps(d).encode()
    p=subprocess.run([EV,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,check=True)
    return json.loads(p.stdout.splitlines()[-1])['projection']['result']
def parts(n,m=None):
    if n==0: yield (); return
    for k in range(min(n,m or n),0,-1):
        for r in parts(n-k,k): yield (k,)+r
def right(p,w):
    n=len(w); seen=set(); c=[]
    for s in range(n):
        k=0
        while s not in seen: seen.add(s); s=w[s]-1; k+=1
        if k: c.append(k)
    inv=sum(w[i]>w[j] for i in range(n) for j in range(i+1,n)); maj=sum(i+1 for i in range(n-1) if w[i]>w[i+1])
    return sorted(c)==sorted(p) and inv==maj
seen=Counter(); bad=0
for n in range(1,5):
    for p in parts(n):
        for w in permutations(range(1,n+1)):
            g=ask((p,w)); want=right(p,w); seen[(want,g)]+=1; bad+=(g=='truth.1(⟨⟩)')!=want
for x in [((),()),0,(),((1,),),((1,),(1,),(1,)),((1,),(0,)),((1,),(2,)),((0,),()),((2,),(1,2)),((1,0),(1,)),((1,1),(1,1)),((1,),1),(1,(1,)),((2,1),(2,1)),(((1,),),((1,),)),((10**40,),(1,))]:
    g=ask(x); seen['shape',g]+=1; bad+=g=='truth.1(⟨⟩)'
print(dict(seen),'bad',bad)
