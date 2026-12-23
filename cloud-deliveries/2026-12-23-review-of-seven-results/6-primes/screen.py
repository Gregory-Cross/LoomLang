"""usage: screen.py DELIVERY OUT.jsonl. Every damaged program on the author's 320 inputs, up to the first wrong label.
Writes the unnoticed ones. Also counts how many would be seen by the 17 fresh rows' frozen price (W, C, events) alone."""
import json,sys,collections,time
from interp import *;from quick import *;import faults
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));T=[json.loads(l) for l in open(b+'/TESTS.jsonl')]
X=[(val(a['input']),a['expected'],a['id'],i) for i,a in enumerate(T)]
q=Quick(p);assert all(label(q.run(x)[0])==e for x,e,_,_ in X)
base=[q.run(x)[1] for x,*_ in X]
hot=collections.deque(X);tot=collections.Counter();un=collections.Counter();by=collections.Counter();old=collections.Counter();out=open(sys.argv[2],'w');t=time.time();slow=0
for d,s,k,tx,df in faults.faults(p):
    m=q.damaged(d,df);tot[d,k]+=1;hit=None;ratio=0
    for j,(x,e,i,n) in enumerate(hot):
        v,c=m.run(x)
        if label(v)!=e: hit=i;del hot[j];hot.appendleft((x,e,i,n));break
        ratio=max(ratio,c/base[n])
    if hit: by[hit]+=1;continue
    un[d,k]+=1
    if ratio>1: slow=max(slow,ratio)
    out.write(json.dumps([d,s,k,tx,round(ratio,2)])+'\n')
kinds=sorted({k for _,k in tot});defs=sorted({d for d,_ in tot})
print('unnoticed/all'.ljust(12),*[k.rjust(10) for k in kinds],'sum'.rjust(12))
for d in defs+['sum']:
    f=lambda c,k:sum(v for (a,b),v in c.items() if (a==d or d=='sum') and (b==k or k=='sum'))
    print(d.ljust(12),*[f'{f(un,k)}/{f(tot,k)}'.rjust(10) for k in kinds+['sum']])
print('largest growth of the number of calls among the unnoticed:',round(slow,2),'| s',round(time.time()-t,1))
