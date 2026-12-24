import json,hashlib,pathlib,sys
from fractions import Fraction as F
from linear_gen import Q,D,start,signed
W=pathlib.Path(sys.argv[2]);p=json.loads((D/'solver.json').read_text())
def linked(xs):
 r=('tuple',)
 for v in reversed(xs):r=('tuple',v,r)
 return r
def frac(x):return ('tuple',signed(x.numerator),x.denominator)
def fstr(n):return f'⟨signed.0({n}),1⟩'
def lsstr(n):
 s='⟨⟩'
 for i in range(n,0,-1):s=f'⟨{fstr(i)},{s}⟩'
 return 'option.1('+s+')'
r=[]
for s in json.loads((D/'BENCH-SYSTEMS.json').read_text()):
 n=s['n'];name='solve-'+s['id'];data=('tuple',n,linked([linked([frac(F(a,s['D']))for a in b])for b in s['B']]))
 doc=start(p,name,data);doc['grant']={'W':10**8,'C':10**7}
 raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/(name+'.json')).write_bytes(raw)
 r.append(dict(name=name,system=s['id'],n=n,m=n,group='solver',expected=lsstr(n),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'PLAN-solver.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
# preserve all earlier plans for the comparator; combined no name overlap
allr=[x for group in ('compare','hand','wrong','bench')for x in json.loads((D/f'PLAN-{group}.json').read_text())]+r
(W/'PLAN.json').write_text(json.dumps(allr,ensure_ascii=False))
