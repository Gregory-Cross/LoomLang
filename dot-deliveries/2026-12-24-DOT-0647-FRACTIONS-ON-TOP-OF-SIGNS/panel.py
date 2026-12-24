"""Frozen manual and sampled mathematical questions, independent Fraction oracle.
Actual evaluator starts carry only public resolved graph and natural-choice inputs.
"""
import sys,pathlib,json,hashlib,csv
from fractions import Fraction as F
from math import gcd
from fraction_gen import P64,Q,D,start,signed
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(exist_ok=True)
program={op:json.loads((D/('program-'+op+'.json')).read_text())for op in ['fromTwo','fracAdd','fracSub','fracMul','fracDiv','fracCmp','wholeRest']}
def frac(a):return ('tuple',signed(a.numerator),a.denominator)
def show_int(a):return 'signed.'+str(0 if a>=0 else 1)+'('+str(abs(a))+')'
def show(a):return f'⟨{show_int(a.numerator)},{a.denominator}⟩'
def oracle(op,a,b):
 if op=='fromTwo':return None if int(b)==0 else F(int(a),int(b))
 if op=='fracAdd':return a+b
 if op=='fracSub':return a-b
 if op=='fracMul':return a*b
 if op=='fracDiv':return None if b==0 else a/b
 if op=='fracCmp':return (a>b)+(a>=b)
 if op=='wholeRest':q=a.numerator//a.denominator;return q,a-q
 raise ValueError(op)
def format_(op,r):
 if r is None:return 'option.0(⟨⟩)'
 if op in ('fromTwo','fracDiv'):return 'option.1('+show(r)+')'
 if op=='fracCmp':return f'order.{r}(⟨⟩)'
 if op=='wholeRest':return f'⟨{show_int(r[0])},{show(r[1])}⟩'
 return show(r)
def hand(op,r):
 if op=='fracCmp':return str(r)
 if r is None:return 'none'
 if op=='wholeRest':return f'{r[0]};{r[1].numerator}/{r[1].denominator}'
 return f'{r.numerator}/{r.denominator}'
rows=[]
def add(name,op,a,b,arm,expected=None,width=None,p=None,data=None):
 r=oracle(op,a,b) if p is None else None
 if expected is not None and p is None:assert hand(op,r)==expected,(name,hand(op,r),expected)
 if p is None:
  p=program[op]
  if op=='fromTwo':data=('tuple',signed(int(a)),signed(int(b)))
  elif op=='wholeRest':data=frac(a)
  else:data=('tuple',frac(a),frac(b))
  expect=format_(op,r)
 else:expect=expected
 d=start(p,name,data);d['grant']={'W':10**8,'C':10**7}
 raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
 (W/'starts'/(name+'.json')).write_bytes(raw)
 rows.append(dict(name=name,op=op,x=str(a),y=str(b),group=arm,width=width,expected=expect,start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
for r in csv.DictReader((D/'HAND-CASES.tsv').open(),delimiter='\t'):
 op=r['op'];a,b=F(r['x']),F(r['y']);add('hand-'+r['id'],op,a,b,'hand',r['expected'])
for width in (1,10,100):
 lo=1<<(width-1);hi=(1<<width)-1
 if width==1:
  fs=[F(1),F(-1),F(0)];ints=[(0,1),(1,1),(-1,1),(1,-1),(1,0)]
 else:
  fs=[F(hi,hi-1),F(-(hi-2),hi-1),F(lo+1,lo),F(-hi,lo),F(hi-1,hi)]
  ints=[(hi,hi-1),(-hi,hi),(hi,-lo),(lo,hi),(lo+1,lo)]
 for i,(a,b) in enumerate(ints):add(f'width-{width}-fromTwo-{i}','fromTwo',F(a),F(b),'width',width=width)
 # Same width for max absolute component; explicit sample, include easy cancellation and unequal signs.
 for op in ('fracAdd','fracSub','fracMul','fracDiv','fracCmp'):
  cand=[(fs[0],fs[0]),(fs[0],fs[1]),(fs[1],fs[2]),(fs[-1],fs[0]),(fs[-1],fs[-1])]
  for i,(a,b)in enumerate(cand):
   if op=='fracDiv' and b==0:continue
   add(f'width-{width}-{op}-{i}',op,a,b,'width',width=width)
 for i,a in enumerate(fs):add(f'width-{width}-wholeRest-{i}','wholeRest',a,F(0),'width',width=width)
# Harmonic sum exact same 20 input values; independent Fraction expected answer.
aa=[F(1,k)for k in range(1,21)];r=sum(aa,F(0));data=('tuple',*(frac(a)for a in aa))
for arm in ('sum-early','sum-late'):
 p=json.loads((D/(arm+'.json')).read_text());add(arm,'sum20',20,0,'sum',show(r),p=p,data=data)
p=json.loads((D/'intersection.json').read_text());add('intersection','intersection',0,0,'example','option.1(⟨'+show(F(8,3))+','+show(F(5,3))+'⟩)',p=p,data=('tuple',*(signed(a)for a in (2,1,1,-1,7,1))))
(W/'PLAN.json').write_text(json.dumps(rows,ensure_ascii=False))
for group in ('hand','width','sum','example'):
 (D/('PLAN-'+group+'.json')).write_text(json.dumps([r for r in rows if r['group']==group],ensure_ascii=False,indent=2)+'\n')
print('starts',len(rows),'groups',[(g,sum(r['group']==g for r in rows))for g in ('hand','width','sum','example')], 'harmonic',r)
