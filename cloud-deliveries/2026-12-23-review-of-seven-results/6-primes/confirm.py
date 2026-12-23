"""usage: confirm.py REF.py-folder REF DELIVERY JUDGED.jsonl SECOND.jsonl
1 EXTRA-TESTS.jsonl on the delivered program: the reference evaluator, the walk with prices, the definition.
2 for each unnoticed and unsound damaged program a shortest false statement about a number >= 2 that it accepts, on the reference evaluator.
3 every other unnoticed, not equivalent one on its example."""
import sys,json,copy,collections,time
a=sys.argv;sys.argv=[a[0]]+a[1:4]
from fresh import go;from interp import *;from quick import *;import faults,corpus,judge,spec,reach
b=a[3];p=json.load(open(b+'/PROGRAM-E3.json'));t0=time.time();lab=lambda r:{'prime.0(⟨⟩)':'prime','composite.0(⟨⟩)':'composite','unknown.0(⟨⟩)':'unknown','truth.0(⟨⟩)':'refused','option.0(⟨⟩)':'refused'}.get(r,'odd')
c=collections.Counter()
for r in map(json.loads,open('EXTRA-TESTS.jsonl')):
    x=val(r['input']);res,W,n,_,_=go(x,r['id']);v=priced(p,x)
    ok=lab(res)==r['expected']==corpus.expected(x) and (W,n)==([v[1],v[2]],v[3]);c['extra right' if ok else 'extra WRONG']+=1
    print(r['id'],r['expected'],res,*W,n,'ok' if ok else 'WRONG')
J={tuple(j[:4]):j for j in map(json.loads,open(a[4]))}
for j in map(json.loads,open(a[5])): J[tuple(j[:4])]=j
C,A,B=judge.sets();more=[val(json.loads(e[0])) for j in map(json.loads,open(a[5])) for e in j[6].values()]
P=[x for x,e in C+B if e=='refused' and type(x) is tuple and x and type(x[0]) is int and x[0]>1]+more;P.sort(key=lambda x:len(json.dumps(corpus.js(x))));q=Quick(p);R=reach.sites(p,P)
for d,s,k,t,df in faults.faults(p):
    j=J.get((d,s,k,t))
    if not j or j[4]=='none': continue
    m=q.damaged(d,df);pr=copy.deepcopy(p);pr['definitions'][d]=df;x=None
    if j[4]=='unsound': x=next((P[i] for i in R[d,s] if not corpus.truth(P[i],label(m.run(P[i],20000)[0]))),None)
    if x is None:
        e=j[6][j[4]];x=val(json.loads(e[0]))
        if j[4]=='unsound': c['unsound, but only on an input whose first part is no number >= 2']+=1
    elif j[4]=='unsound': c['unsound with a number >= 2']+=1
    mine=label(m.run(x)[0]);res,W,n,_,_=go(x,'x',pr);v=priced(pr,x);same=lab(res)==mine and (W,n)==([v[1],v[2]],v[3]) and mine!=corpus.expected(x)
    c[j[4]+(' confirmed' if same else ' NOT CONFIRMED')]+=1
    print(j[4],f'{d}.{s}',k,'|',t[:75],'|',json.dumps(corpus.js(x),separators=(',',':')).replace('["pcert",0,[]]','L'),'->',res,'' if same else 'NOT CONFIRMED')
print(dict(c),'s',round(time.time()-t0))
