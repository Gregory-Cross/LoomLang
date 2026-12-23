"""Own reader against (1) the author's 303 recorded model/native numbers, (2) the evaluator built here."""
import json,random,collections
from lib import *
res=collections.Counter()
for f,w in ((B+'/arch/PREDICTIONS.jsonl','p'),(A+'/EXTENSION-PREDICTIONS.jsonl','x'),(A+'/EXTRA-PREDICTIONS.jsonl','p'),(B+'/arch/SCALE-NATIVE.jsonl','p')):
    rows=[json.loads(l) for l in open(f)];out=fast([frz(r['input']) for r in rows],w)
    for r,o in zip(rows,out):
        cl=int(o[0][4:]) if o[0].startswith('code') else None
        if 'W' in r:ok=(r['W'],r['C'],r['E'],r['out'],r['claim'])==(o[1],o[2],o[3],o[4],cl);res[f.split('/')[-1],'same' if ok else 'DIFFERENT']+=1
        else:res[f.split('/')[-1],'author capped; mine %s'%(o,)]+=1
        if cl!=r['expected']:print('expected differs',r['key'],r['expected'],o)
for k,c in res.items():print(c,k)
rng=random.Random(1);cnt=collections.Counter();objs=[]
for f,w in ((B+'/arch/PREDICTIONS.jsonl','p'),(A+'/EXTENSION-PREDICTIONS.jsonl','x')):
    rows=[json.loads(l) for l in open(f)];rows=[r for r in rows if r.get('W',10**9)<60000]
    objs+=[(frz(r['input']),w) for r in rng.sample(rows,min(len(rows),40))]
# random junk shapes too
def junk(d):
    k=rng.random()
    if d==0 or k<.4:return rng.randrange(6)
    if k<.5:return Case(rng.choice([('option',0,junk(d-1)),('truth',1,()),('order',rng.randrange(3),junk(d-1)),('code',rng.randrange(4),())]))
    return tuple(junk(d-1) for _ in range(rng.randrange(7)))
import copy
def put(x,path,y):
    if not path:return y
    return x[:path[0]]+(put(x[path[0]],path[1:],y),)+x[path[0]+1:]
def paths(x,p=()):
    yield p
    if type(x)==tuple:
        for i,y in enumerate(x):yield from paths(y,p+(i,))
base=[o for o in objs]
for _ in range(120):
    o,w=rng.choice(base);objs.append((put(o,rng.choice(list(paths(o))),junk(2)),w))
for w in 'px':
    os_=[o for o,x in objs if x==w];fo=fast(os_,w)
    for o,f in zip(os_,fo):
        e=evaluate(start(o,which=w));same=e['exit']==0 and (e['paid'],e['E'],e['out'])==([f[1],f[2]],f[3],f[4]);cnt['evaluator '+w+(' same ' if same else ' DIFFERENT ')+f[4]]+=1
        if not same:print(f,e)
print(json.dumps(cnt,indent=1,ensure_ascii=False))
