"""The reference evaluator against my evaluators, on the author's inputs, my gap inputs and searched ones. environment: RESULT, REF, REFPY
usage: reference.py [plant]    plant: my Compare gives `equal` for `greater`"""
from guards import *
import graphs
from collections import Counter
plant=len(sys.argv)>1
if plant: graphs.o_compare=lambda a,b:(LT if a<b else EQ) if type(a) is int and type(b) is int else NONE
rng=random.Random(7);run=compiled();cnt=Counter();led=[json.loads(l) for l in open(R+'/MODEL.jsonl')];led={r['id']:r for r in led if not r['fast']}
if not plant:
    ok=0
    for r,x in zip(DATA,AUTHOR):
        v=priced(PROG,CONST,x);l=led[r['id']];ok+=v[1:]==(l['W'],l['C'],l['E']) and (v[0].v if v[0].t==0 else None)==l['result']
    print('author price ledger: rows where my priced walk gives the same value, work, construction, events:',ok,'of',len(AUTHOR))
co=list(counts(2,2));acc=[x for x in co if accepted(run,x)];bi=[x for _,x in big(60,3)];bi=[x for x in bi if len(show(x))<900]
light=[i for i,r in enumerate(DATA) if led[r['id']]['W']<50000]
xs=[('author accepted',AUTHOR[i]) for i in rng.sample([i for i in light if DATA[i]['expected'] is not None],14)]+[('author refused',AUTHOR[i]) for i in rng.sample([i for i in light if DATA[i]['expected'] is None],12)]
xs+=[('gap',load(g['data'])) for g in GAP]+[('counts accepted',x) for x in rng.sample(acc,min(14,len(acc)))]+[('counts, anything',x) for x in rng.sample(co,14)]+[('larger, accepted',x) for x in (lambda q:rng.sample(q,min(6,len(q))))([x for x in bi if accepted(run,x)])]+[('larger, changed',x) for x in rng.sample(bi,8)]+[('one odd value',x) for x in rng.sample(list(odd()),25)]
if plant: xs=xs[::6]
for i,(tag,x) in enumerate(xs):
    v=priced(PROG,CONST,x);f=run.main(x);r=refrun(os.environ['REFPY'],os.environ['REF'],start(PROG,DOC['pool'],DECL,x,'s%d'%i,builtin=()))
    same=r==(show(v[0]),*v[1:]) and f==v[0]
    cnt[(tag,show(v[0]) if same else 'DIFFERS')]+=1
print('reference evaluator, value + work + construction + events:','planted' if plant else '',len(xs),'runs');[print('  ',*k,n) for k,n in sorted(cnt.items())]
if not plant:
    for name,g in (('a > 0 natural',GAP[0]),('p has the agreed form',GAP[3])):
        print('  graph without the guard "%s", reference evaluator answers'%name,refrun(os.environ['REFPY'],os.environ['REF'],start(dict(G)[name],DOC['pool'],DECL,load(g['data']),'m',builtin=()))[0],'on',g['data'])
    for g in GAP: assert outcome(run,load(g['data'])) is None and outcome(compiled(dict(G)[g['guard']]),load(g['data'])) is not None,g
    print('gap inputs: all',len(GAP),'refused by the delivered graph, each answered when its guard is taken away')
    def mul(a,b):
        c=[0]*(len(a)+len(b)-1)
        for i,u in enumerate(a):
            for j,w in enumerate(b): c[i+j]+=u*w
        return c
    print('my priced walk on x(x-1)...(x-d+1), whole line, remainders without common factor (work, construction, events):')
    for d in (4,6,8,10,12):
        p=[1]
        for r in range(d): p=mul(p,[-r,1])
        v=priced(PROG,CONST,offer(p,MINF,PINF,chain(p),d));print('  degree',d,show(v[0]),v[1:])
