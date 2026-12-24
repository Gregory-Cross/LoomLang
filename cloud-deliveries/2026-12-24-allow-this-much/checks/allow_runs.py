"""Does the evaluator agree with examples/allow.py?  allow_runs.py CLONE BUILD [SEED [PART/OF]]
For each shelf input and for made ones: with the allowance said the run ends (a result, or 07's failure); with one unit less than the counted price, of either kind, it stops; paid = counted."""
import sys,random,tempfile
from pathlib import Path
clone,build=Path(sys.argv[1]),Path(sys.argv[2]);sys.path.insert(0,str(clone/'examples'))
import allow,run
rnd=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 1)
rows={r['name']:r for r in run.load((run.ROOT/'catalogue.json').read_bytes())}
ev=build/'evaluator';sha=run.sha(ev.read_bytes());lock=Path(tempfile.gettempdir())/f'allow-{rnd.random()}.lock'
def go(name,data,W,C):
    row=rows[name];t=run.load((run.ROOT/name/'program.json').read_bytes())
    doc,b,_=run.make_start(t,row['kind'],{'data':data,'grant':{'W':W,'C':C}},row.get('profile','a3b-pair'))
    out,err,rc,caps,_=run.acquire(ev,sha,lock,doc,b)
    if rc or caps or err:return None
    return run.observe(out,doc)[:2]
some=[(r,run.load((run.ROOT/r/a['input']).read_bytes())['data']) for r in rows for a in run.load((run.ROOT/r/'answers.json').read_bytes())]
n=lambda d:rnd.getrandbits(rnd.randint(1,d))
for _ in range(5):
    some+=[('01-add-and-budget',n(80)),('02-larger-number',n(5)),('02-larger-number',[n(4)]),('03-recursive-sum',n(8)),('03-recursive-sum',[]),('04-tuple-sum',[n(30) for _ in range(rnd.randint(0,9))]),('04-tuple-sum',[1,[2]]),
           ('05-first-rule',[n(9)]),('06-check-a-double',[n(20),n(20)]),('06-check-a-double',[n(3)]),('07-exact-difference',[n(9),n(9)]),('07-exact-difference',n(9)),('19-primes-below',n(8))]
    N=rnd.randint(1,300);some.append(('14-changing-table',[N,[[rnd.randrange(N),n(20)] for _ in range(rnd.randint(0,12))],[rnd.randrange(N) for _ in range(rnd.randint(0,12))]]))
    w=rnd.randint(2,5);some.append(('18-sorting-network',[w,[sorted(rnd.sample(range(w),2)) for _ in range(rnd.randint(0,9))]]))
    some.append(('16-proth-prime',[13*2**5+1,13,5,n(8)])) if _%2 else some.append(('16-proth-prime',[n(9),n(3)]))
part,of=map(int,(sys.argv[4] if len(sys.argv)>4 else "0/1").split("/"));some=some[part::of]
tally={}
for name,data in some:
    row=rows[name];t=run.load((run.ROOT/name/'program.json').read_bytes());x={'data':data,'grant':{'W':0,'C':0}}
    doc=run.make_start(t,row['kind'],x,row.get('profile','a3b-pair'))[0]
    W,C,_=allow.count(doc);said,am=allow.say(row,'x',x,False)
    def note(k):tally[k]=tally.get(k,0)+1
    def due(ok,what):
        note(what if ok else 'WRONG '+what)
        if not ok:print('WRONG',what,name,str(data)[:80],W,C,am)
    r=go(name,data,W,C)
    if r is None:note('no complete record (30 s or 64 MiB)');continue
    due('stop' not in r[0] and r[1]==[W,C],'counted price paid exactly')
    due('stop' in go(name,data,W-1,C)[0],'stops with one work less')
    if C:due('stop' in go(name,data,W,C-1)[0],'stops with one construction less')
    if am:
        r=go(name,data,*am);due(r and 'stop' not in r[0] and r[1]==[W,C],'allowance said is enough: '+said.rsplit(': ',1)[1])
    else:note('no proved number')
for k in sorted(tally):print(tally[k],k)
