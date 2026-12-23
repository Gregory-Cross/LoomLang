"""usage: cover.py DELIVERY JUDGED.jsonl SECOND.jsonl OUT.jsonl [KIND]. The least number of further inputs that see every damaged program which
the author's 320 inputs miss and which is not equivalent. Pool: corpus.py, set A and B of judge.py, set 1 and the finds of second.py."""
import json,sys,time,collections
from interp import *;from quick import *;import faults,corpus,judge,spec,reach
b=sys.argv[1];p=json.load(open(b+'/PROGRAM-E3.json'));t0=time.time()
J={tuple(j[:4]):j for j in map(json.loads,open(sys.argv[2]))};X=[]
for j in map(json.loads,open(sys.argv[3])): J[tuple(j[:4])]=j;X+=[val(json.loads(e[0])) for e in j[6].values()]
Q={k:j for k,j in J.items() if j[4]!='none' and (len(sys.argv)<6 or j[4]==sys.argv[5])};print('to be seen:',collections.Counter(j[4] for j in Q.values()))
C,A,B=judge.sets();P=list(dict.fromkeys([x for x,_ in C+A+B if len(json.dumps(corpus.js(x)))<700]+X));E=[corpus.expected(x) for x in P]
base=Quick(p);R=reach.sites(p,P);sees=collections.defaultdict(set);keys=[]
for d,s,k,t,df in faults.faults(p):
    if (d,s,k,t) not in Q: continue
    m=base.damaged(d,df);i=len(keys);keys.append((d,s,k,t))
    for j in R[d,s]:
        if label(m.run(P[j],20000)[0])!=E[j]: sees[j].add(i)
size=lambda j:len(json.dumps(corpus.js(P[j])))
cols={}
for j,c in sees.items():
    c=frozenset(c)
    if c not in cols or size(j)<size(cols[c]): cols[c]=j
L=[c for c in cols if not any(c<o for o in cols)];print('pool',len(P),'| inputs that see something',len(sees),'| maximal ones',len(L),'| programs seen by none',len(keys)-len(set().union(*L)),'| s',round(time.time()-t0))
best=[None];nodes=[0]
def go(left,chosen,avail):
    nodes[0]+=1
    if nodes[0]>300000: return
    if not left:
        if best[0] is None or len(chosen)<len(best[0]): best[0]=list(chosen)
        return
    # lower bound: programs that no available input sees two of
    lb=0;rest=set(left)
    for i in sorted(left,key=lambda i:sum(i in c for c in avail)):
        if i in rest: lb+=1;rest-=set().union(*[c for c in avail if i in c])
    if best[0] is not None and len(chosen)+lb>=len(best[0]): return
    i=min(left,key=lambda i:sum(i in c for c in avail))
    for c in sorted([c for c in avail if i in c],key=lambda c:-len(c&left)): go(left-c,chosen+[c],avail)
go(frozenset(range(len(keys))),[],L)
print('least number of inputs:',len(best[0]),'(all cases tried)' if nodes[0]<=300000 else '(capped, an upper bound)','| nodes',nodes[0])
left=set(range(len(keys)));T=[]
for c in sorted(best[0],key=lambda c:-len(c)): new=c&left;left-=c;T.append((cols[c],new,c))
with open(sys.argv[4],'w') as f:
    for n,(j,new,c) in enumerate(T,1):
        w=collections.Counter(Q[keys[i]][4] for i in new)
        f.write(json.dumps(dict(id=f'site{n}',input=corpus.js(P[j]),expected=E[j],group='site',n=corpus.js(P[j])[0] if type(corpus.js(P[j])) is list and corpus.js(P[j]) else None),separators=(',',':'))+'\n')
        print(f'site{n}',E[j],json.dumps(corpus.js(P[j]),separators=(',',':'))[:150],'| sees',len(c),'new',len(new),dict(w),'e.g.',keys[min(new)] if new else '')
print('s',round(time.time()-t0))
