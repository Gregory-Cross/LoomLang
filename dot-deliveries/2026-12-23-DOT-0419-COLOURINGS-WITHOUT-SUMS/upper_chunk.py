import json,pathlib,hashlib
from e3 import *
from upper import upper_graph
from model import model
import native
P=pathlib.Path('.');W=P/'../work'
tree=json.loads((P/'S3-upper.tree.json').read_text())
n=14;r=3
def batchgraph(prefixes):
    g=upper_graph('schur',n,r);t=loc('t')
    tests=[]
    for j,p in enumerate(prefixes):
        tests.append(bind('node',get(t,const(j)),
            bind('p',get(loc('node'),const(0)),
                guard_eq(length(loc('p')),const(len(p)),
                    cond(all_of([guard_eq(get(loc('p'),const(i)),const(c)) for i,c in enumerate(p)]),
                         call('verify',loc('node')),F)))))
    g['definitions']['check']=defn('check',['t'],guard_eq(length(t),const(len(prefixes)),all_of(tests)))
    return g
def mk(nodes,label):
    g=batchgraph([x[0] for x in nodes]);d=make_start(g,nodes,max(n,len(nodes)),label,W=50_000_000,C=10_000_000)
    price=model(d);assert price['output'][:3]==('case','truth',1)
    return g,d,price
front=[]
def cut(x):
    _,_,m=mk([x],'singleton')
    if m['E']<=10000:
        front.append((x,m['E']));return
    assert x[1]==1 and len(x[2])==3
    for y in x[2]:cut(y)
cut(tree)
# Separate coverage validation: traverse only prefix tree above cuts; no leaf conflict truth relied on.
Fset={tuple(x[0]):x for x,e in front};assert len(Fset)==len(front)
found=set()
def cover(node,p):
    assert node[0]==p and len(node)==3
    t=tuple(p)
    if t in Fset:assert Fset[t]==node;found.add(t);return
    assert node[1]==1 and len(p)<n and len(node[2])==r
    for c in range(r):cover(node[2][c],p+[c])
cover(tree,[0]);assert found==set(Fset)
assert all(not(p!=q and q[:len(p)]==p) for p in found for q in found)
batches=[];cur=[];e=0
for x,m in front:
    if cur and e+m>12000:batches.append(cur);cur=[];e=0
    cur.append(x);e+=m
if cur:batches.append(cur)
(P/'UPPER-CUT.json').write_bytes(raw(dict(frontier=[dict(prefix=x[0],singleton_events=m) for x,m in front],
                  batches=[[x[0] for x in xs] for xs in batches])))
print('frontier',len(front),'batches',len(batches),flush=True)
with (P/'UPPER-CHUNKS.jsonl').open('w') as out:
    for i,xs in enumerate(batches):
        label='S3-upper-batch'+str(i)
        g,d,price=mk(xs,label);assert price['E']<=12000
        b=raw(d);p=W/(label+'.start.json');p.write_bytes(b)
        row=native.run(p,'truth.1(⟨⟩)',dict(key=label,start_sha256=hashlib.sha256(b).hexdigest(),model=price))
        row['model']=price;row['program_sha256']=hashlib.sha256(raw(g)).hexdigest();row['prefixes']=[x[0] for x in xs]
        out.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');out.flush()
        print(i,row['status'],row.get('reason',''),row.get('E'),flush=True)
