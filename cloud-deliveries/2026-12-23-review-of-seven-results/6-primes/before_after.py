"""usage: before_after.py DELIVERY. Number of damaged programs (of all) that no label shows: with the old 307 inputs, the delivered 320, and 320+30."""
import json,sys,collections
from interp import *;from quick import *;import faults
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));T=[json.loads(l) for l in open(b+'/TESTS.jsonl')]+[json.loads(l) for l in open('EXTRA-TESTS.jsonl')]
X=collections.deque((val(a['input']),a['expected'],0 if i<307 else 1 if i<320 else 2) for i,a in enumerate(T));q=Quick(p);assert all(label(q.run(x)[0])==e for x,e,_ in X)
part=sorted;L=[collections.deque(x for x in X if x[2]==z) for z in(0,1,2)];un=[0,0,0];tot=0
for d,s,k,t,df in faults.faults(p):
    m=q.damaged(d,df);tot+=1
    for z in(0,1,2):
        hit=False
        for j,x in enumerate(L[z]):
            if label(m.run(x[0])[0])!=x[1]: hit=True;del L[z][j];L[z].appendleft(x);break
        if hit: break
        un[z]+=1
print('damaged programs',tot,'| unnoticed with 307, 320, 320+30 inputs:',un)
