import pathlib,sys,json,hashlib,copy
from fractions import Fraction as F
from finder import find,common,validate
from linear_gen import Q,D,signed,start
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(exist_ok=True)
hand=json.loads((D/'HAND.json').read_text());wrong=json.loads((D/'WRONG.json').read_text());by={r['id']:r for r in hand}
program={a:json.loads((D/f'checker-{a}.json').read_text())for a in ('I','F')}
def frac(x):return ('tuple',signed(x.numerator),x.denominator)
def data(s,tag,w,d,arm):
 B=s['B'];scale=s['D']
 if arm=='I':return ('tuple',s['n'],('tuple',*(('tuple',*(signed(x)for x in r))for r in B)),scale,tag,('tuple',*(signed(x)for x in w)),d)
 assert scale>0 and d>0
 return ('tuple',s['n'],('tuple',*(('tuple',*(frac(F(x,scale))for x in r))for r in B)),1,tag,('tuple',*(frac(F(x,d))for x in w)),1)
rows=[]
def add(name,s,tag,w,d,arm,group,expected,family=None):
 p=program[arm];doc=start(p,name,data(s,tag,w,d,arm));doc['grant']={'W':10**8,'C':10**7}
 raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/(name+'.json')).write_bytes(raw)
 rows.append(dict(name=name,system=s['id'],n=s['n'],m=len(s['B']),arm=arm,group=group,tag=tag,w=w,d=d,family=family,expected=str(expected),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
def good(s):
 k,v=find(s['n'],s['B']);w,d=common(v);assert validate(s['n'],s['B'],k,w,d)==k;return k,w,d
# Three systems, same exact rational problem and solution/no cert, before choosing arm.
for ident in ('10','12','19'):
 s=by[ident];k,w,d=good(s)
 for a in ('I','F'):add(f'compare-{ident}-{a}',s,k,w,d,a,'compare',k)
for s in hand:
 k,w,d=good(s);add('hand-'+s['id'],s,k,w,d,'I','hand',k)
for r in wrong:
 s=by[r['ref']];assert validate(s['n'],s['B'],r['tag'],r['w'],r['d'])==0
 add('wrong-'+r['id'],s,r['tag'],r['w'],r['d'],'I','wrong',0)
# Both dense and banded panels: strict diagonal dominance, deliberately fixed solution 1..n.
bench=[]
for n in (3,6,12):
 for family in ('dense','band'):
  A=[[n+3+i if i==j else (1 if (i+j)%2==0 else -1)if family=='dense' or abs(i-j)==1 else 0 for j in range(n)]for i in range(n)]
  B=[r+[sum((j+1)*c for j,c in enumerate(r))]for r in A]
  s=dict(id=f'{family}-{n}',n=n,B=B,D=1);bench.append(s);k,w,d=good(s);assert k==1 and w==list(range(1,n+1)) and d==1
  for a in ('I','F'):add(f'bench-{family}-{n}-{a}',s,k,w,d,a,'bench',k,family)
(D/'BENCH-SYSTEMS.json').write_text(json.dumps(bench,indent=2)+'\n')
for group in ('compare','hand','wrong','bench'):
 (D/f'PLAN-{group}.json').write_text(json.dumps([r for r in rows if r['group']==group],indent=2)+'\n')
(W/'PLAN.json').write_text(json.dumps(rows))
print(len(rows),'offers',[(g,sum(r['group']==g for r in rows))for g in ('compare','hand','wrong','bench')])
