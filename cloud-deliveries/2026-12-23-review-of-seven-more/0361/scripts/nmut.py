"""Planted faults seen on the evaluator: each guard loss with its proposed input, right library and mutant; plus huge integers."""
import json,copy,random
from interp import *;from oracle import *;from proposed import P;from native import batch
from lite import run
L=json.load(open('L.json'));D=L['program']['definitions']
def arm(d,n,j):
    X=json.loads(json.dumps(L));v=X['program']['definitions'][d]
    if n not in v['sites']: raise KeyError
    b=dict(v['sites'][n][3])[j];old=v['sites'][n];keep={}
    v['sites'][n]=v['sites'][b]
    s=json.dumps(v)
    if v['sites'][n][0]=='case_of': s=s.replace('"%s.%s.b'%(d,b),'"%s.%s.b'%(d,n))
    if v['sites'][n][0]=='let': s=s.replace('"%s.%s"'%(d,b),'"%s.%s"'%(d,n))
    v=json.loads(s);st=v['sites']   # drop what no longer hangs on the root: the evaluator refuses loose sites
    todo=[v['root']] if 'root' in v else [r['body'] for r in v['rules']]
    while todo:
        k=todo.pop()
        if k in keep: continue
        x=keep[k]=st[k];t=x[0]
        todo+={'call':lambda:x[2],'prim':lambda:x[2],'tuple':lambda:x[1],'let':lambda:x[1:],'get':lambda:x[1:],'length':lambda:x[1:],'case':lambda:[x[3]],'case_of':lambda:[x[1],*[b for _,b in x[3]],*([x[4]] if x[4] else [])]}.get(t,lambda:[])()
    v['sites']={k:st[k] for k in st if k in keep};X['program']['definitions'][d]=v;return X
def main():
    r=run(batch(L,[(o,x) for o,x,_ in P])[0]);print('unchanged',r['status'],r['result']==show(tuple(e for *_,e in P)),len(P),'proposed inputs')
    base=[e for *_,e in P]
    for d,n,w,*q in json.load(open('mut.json')):
        if q[0] is not None or q[2] is None: continue
        r=run(batch(arm(d,n,int(w[3])),[(o,x) for o,x,_ in P])[0]);one=str(r['result'])
        print(d,n,w,r['status'],'differs from the right answers:',one!=show(tuple(base)),r['stderr'][:100])
big(main)
