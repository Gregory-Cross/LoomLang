"""The reference evaluator against my evaluators, on the author's inputs, my gap inputs and searched ones. environment: RESULT, REF, REFPY
usage: reference.py [plant]    plant: my Compare gives `equal` for `greater`"""
from guards import *
import graphs
from collections import Counter
plant=len(sys.argv)>1
if plant: graphs.o_compare=lambda a,b:(LT if a<b else EQ) if type(a) is int and type(b) is int else NONE
GAP=[json.loads(l) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'GAP-INPUTS.jsonl'))]
rng=random.Random(7);run=Fast(PROG,CONST);cnt=Counter();led=[json.loads(l) for i in range(5) for l in open(f'{R}/MODEL-PREDICTIONS-0{i}.jsonl')];led={r['name']:r for r in led}
if not plant:
    ok=sum((lambda v:(v[1:]==(led[n]['W'],led[n]['C'],led[n]['E']) and v[0]==val(led[n]['model_result'])))(priced(PROG,CONST,x)) for n,x in zip(NAMES,AUTHOR))
    print('author price ledger: rows where my priced walk gives the same value, work, construction, events:',ok,'of',len(AUTHOR))
    for n in(16,64,512,4096):
        g=[(i,) for i in range(1,n+1)];x=(n,n,K('representation',1,tuple(g)),K('certificate',0,(tuple((i,1) for i in range(1,n+1)),tuple((i,0) for i in range(1,n+1)))))
        r=led[f'scale-sparse-{n}'];v=priced(PROG,CONST,x);print(' scale-sparse',n,v[1:],v[1:]==(r['W'],r['C'],r['E']))
small=[x for x in tight()] if not plant else [x for _,x in zip(range(20000),tight())]
acc=[x for x in small if run.main(x) in(LARGEST,NOCOMP)]
xs=[('author accepted',x) for n,x in zip(NAMES,AUTHOR) if EXP[n]!='refused' and len(x[2].v)<8]+[('author refused',x) for x in rng.sample([x for n,x in zip(NAMES,AUTHOR) if EXP[n]=='refused'],25)]
xs+=[('gap',val(g['obj'])) for g in GAP]+[('searched accepted',x) for x in rng.sample(acc,min(20,len(acc)))]+[('searched, anything',x) for x in rng.sample(small,25)]+[('one odd value',x) for x in rng.sample([x for _,x in zip(range(60000),odd())],25)]
if plant: xs=xs[::6]
for i,(tag,x) in enumerate(xs):
    v=priced(PROG,CONST,x);f=run.main(x);r=refrun(os.environ['REFPY'],os.environ['REF'],start(PROG,POOL,DECL,x,'s%d'%i,builtin=('empty','none')))
    same=r==(show(v[0]),*v[1:]) and f==v[0]
    cnt[(tag,show(v[0]) if same else 'DIFFERS')]+=1
print('reference evaluator, value + work + construction + events:','planted' if plant else '',len(xs),'runs');[print('  ',*k,n) for k,n in sorted(cnt.items())]
if not plant:
    for name,x in (('dense: edge test',val(GAP[0]['obj'])),('|M| = |C|',val(GAP[0]['obj'])[:3]+(K('certificate',0,(((0,1),),((0,0),))),))):
        print('  graph without the guard "%s", reference evaluator answers'%name,refrun(os.environ['REFPY'],os.environ['REF'],start(dict(G)[name],POOL,DECL,x,'m',builtin=('empty','none')))[0],'on',show(x))
    for g in GAP: assert answer(run,val(g['obj']))=='refused' and answer(Fast(dict(G)[g['guard']],CONST),val(g['obj']))!='refused',g
    print('gap inputs: all',len(GAP),'refused by the delivered graph, each answered when its guard is taken away')
