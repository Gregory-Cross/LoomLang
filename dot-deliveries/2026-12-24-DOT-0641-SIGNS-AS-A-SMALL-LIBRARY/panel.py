from pathlib import Path
import csv,hashlib,json,sys,itertools
from generate import OPS,start,signed
w=Path(sys.argv[1]);q=Path(sys.argv[2]);out=w/'starts';out.mkdir()
progs={p.stem:json.loads(p.read_text())for p in (w/'programs').glob('*.json')}
H=lambda b:hashlib.sha256(b).hexdigest()
def show(n):return f'signed.{0 if n>=0 else 1}({abs(n)})'
def fmt(op,x,y,arm):
 if op=='compare':return f'order.{0 if x<y else 1 if x==y else 2}(⟨⟩)'
 if op=='dividePositive':
  if y==0:return 'option.0(⟨⟩)'
  q,r=divmod(x,y);return f'⟨{show(q) if arm=="signed" else q},{r}⟩'
 if op=='abs':return str(abs(x))
 n={'fromNat':lambda:x,'negate':lambda:-x if arm=='signed' else 0,'add':lambda:x+y,'subtract':lambda:x-y if arm=='signed' else max(x-y,0),'multiply':lambda:x*y}[op]()
 return show(n) if arm=='signed' else str(n)
plan=[];seen=set()
def add(name,op,x,y,arm,group,width=None,parent=None,expected=None):
 opi=OPS.index(op);data=('tuple',opi,x if (arm=='plain' or op=='fromNat') else signed(x),y if (arm=='plain' or op in ('fromNat','abs','negate','dividePositive')) else signed(y))
 b=(json.dumps(start(progs[arm],name,data),ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert name not in seen;seen.add(name);(out/(name+'.json')).write_bytes(b)
 got=fmt(op,x,y,arm);assert expected is None or expected==got
 plan.append(dict(name=name,op=op,x=x,y=y,arm=arm,group=group,width=width,parent=parent,expected=got,start_sha=H(b),start_bytes=len(b),observers=['ordinary','linked-exact'] if group=='hand' else ['ordinary']))
for row in csv.DictReader((q/'delivery/HAND-CASES.tsv').open(),delimiter='\t'):
 op=row['op'];x=int(row['x']);y=int(row['y']);e=row['expected']
 if op=='compare':ex=f'order.{e}(⟨⟩)'
 elif op=='dividePositive':
  ex='option.0(⟨⟩)' if e=='none' else f'⟨{show(int(e.split(",")[0]))},{int(e.split(",")[1])}⟩'
 elif op=='abs':ex=e
 else:ex=show(int(e))
 add('hand-'+row['id'],op,x,y,'signed','hand',expected=ex)
# Arithmetic width samples, magnitude distinct. Baseline each unique magnitude pair per op and width once.
for width in [1,10,100]:
 mags=[0,1] if width==1 else [1<<(width-1),(1<<(width-1))+1,(1<<width)-1]
 signs=sorted({s*n for n in mags for s in (-1,1)})
 assert all(max(1,n.bit_length())==width for n in mags)
 base={}
 def pair(op,x,y,serial):
  pid=f'w{width}-{op}-{serial:03d}'
  key=(op,abs(x),abs(y))
  if key not in base:
   base[key]='plain-'+pid
   add(base[key],op,abs(x),abs(y),'plain','price',width)
  add('signed-'+pid,op,x,y,'signed','price',width,parent=base[key])
 for op in OPS:
  if op=='fromNat':pairs=[(x,0)for x in mags]
  elif op in ('negate','abs'):pairs=[(x,0)for x in signs]
  elif op=='dividePositive':pairs=list(itertools.product(signs,[x for x in mags if x>0]))
  else:pairs=list(itertools.product(signs,signs))
  for i,(x,y) in enumerate(pairs):pair(op,x,y,i)
for arm in ['det-before','det-after']:
 name=arm;b=(json.dumps(start(progs[arm],name,('tuple',2,7,3,4)),separators=(',',':'))+'\n').encode()
 (out/(name+'.json')).write_bytes(b);plan.append(dict(name=name,op='determinant',x=None,y=None,arm=arm,group='det',width=None,parent=None,expected=show(-13),start_sha=H(b),start_bytes=len(b),observers=['ordinary','linked-exact']))
(w/'PLAN.json').write_text(json.dumps(plan,separators=(',',':'))+'\n')
print('starts',len(plan),'offers',sum(len(r['observers'])for r in plan),'groups',[(g,sum(r['group']==g for r in plan))for g in ['hand','price','det']])
