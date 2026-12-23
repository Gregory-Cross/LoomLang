"""usage: compare.py REF.py-folder REF DELIVERY COUNT SEED. Random damaged programs, each on 2 random inputs:
quick.py, the plain walk with prices, and the reference evaluator must agree (answer; W, C, events where the walk has them)."""
import sys,json,random,copy,collections
sys.argv,a=[sys.argv[0]]+sys.argv[1:4],sys.argv
from fresh import go;from interp import *;from quick import *;import faults,corpus
b=a[3];random.seed(int(a[5]));p=json.load(open(b+'/PROGRAM-E3.json'));q=Quick(p)
F=list(faults.faults(p));by=collections.defaultdict(list)
for f in F: by[f[2]].append(f)
X=[(val(r['input']),r['expected']) for r in map(json.loads,open(b+'/TESTS.jsonl'))];X=[x for x in X if q.run(x[0])[1]<120];C=X*20+corpus.corpus()
fm=lambda v:f'{v.ch}.{v.t}(⟨⟩)' if type(v) is K and v.v==() else None
c=collections.Counter()
for i in range(int(a[4])):
    k=sorted(by)[i%len(by)];d,s,_,tx,df=random.choice(by[k]);m=q.damaged(d,df);pr=copy.deepcopy(p);pr['definitions'][d]=df
    # one input that sees the fault, if a short search finds it, and one at random
    ys=random.sample(C,200);hit=[y for y in ys if label(m.run(y[0],5000)[0])!=y[1]][:1]
    for x,e in hit+[random.choice(C)]:
        v,calls=m.run(x,5000)
        if v=='stop': c['stop in quick: not compared']+=1;continue
        w=priced(pr,x);res,W,n,_,_=go(x,'x',pr)
        good=v==w[0] and (W,n)==([w[1],w[2]],w[3]) and (fm(v) is None or res==fm(v))
        c['compared']+=1;c['answer differs from the healthy one']+=label(v)!=e;c['kind '+k]+=1
        if fm(v) is None: c['answer is no constant; only W,C,events compared']+=1
        if not good: c['DIFFERENT']+=1;print('DIFFERENT',d,s,tx,corpus.js(x),v,w[1:],res,W,n)
print(dict(c))
