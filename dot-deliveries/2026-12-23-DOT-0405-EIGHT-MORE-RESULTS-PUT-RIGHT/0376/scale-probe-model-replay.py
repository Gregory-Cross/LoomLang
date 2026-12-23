from pathlib import Path
import sys,json,importlib.util,math,hashlib,collections
from fractions import Fraction as Q
p=Path(sys.argv[1]).resolve();spec=importlib.util.spec_from_file_location('replay',p/'replay-model.py');m=importlib.util.module_from_spec(spec);sys.modules['replay']=m;spec.loader.exec_module(m)
program=json.loads((p/'PROGRAM.json').read_text());pool=json.loads((p/'LITERAL-POOL.json').read_text())
class CacheMeter(m.Meter):
 def __init__(self,d):super().__init__(d);self.cached=None;self.record=None
 def pay(self,row,w,c):
  super().pay(row,w,c)
  if self.record is not None:self.record.append((row,w,c))
 def call(self,n,args):
  if n!='term3' or args[0]!=m.Case('zrow',0,0):return super().call(n,args)
  if self.cached is None:
   self.record=[]
   try:a=super().call(n,args);assert a==args[3];rows=self.record
   finally:self.record=None
   self.cached=(rows,sum(w for _,w,c in rows),sum(c for _,w,c in rows),len(rows));return a
  rows,W,C,E=self.cached
  if self.W+W>self.cap:
   for r,w,c in rows:super().pay(r,w,c)
   raise AssertionError('unreachable full zero term')
  self.W+=W;self.C+=C;self.E+=E;return args[3]
def z(x):return {'case':['zrow',0,x] if x>=0 else ['zrow',1,-x-1]}
def make(n):
 if p.name=='0372':return [[[1,1,[]]]+[[1,0,[i-1]] for i in range(1,n)],[[1,0,n]]+[[1,i,0] for i in range(1,n)],n-1,1]
 h=math.lcm(*range(1,n+1));return [n,[[z(2 if i==j else -1 if abs(i-j)==1 else 0) for j in range(n)] for i in range(n)],0,[h,h,[[z(h if i==j else -h*i//(i+1) if j==i-1 else 0) for j in range(n)] for i in range(n)],[z(h*(i+2)//(i+1)) for i in range(n)],[]]]
# Exact root hash: 0372 compact no LF, 0376 newline; verify on regenerated input.
for r in [json.loads(l) for l in (p/'SCALE-PROBES.jsonl').read_text().splitlines()]:
 n=r['n'];x=make(n); b=(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+('\n' if p.name=='0376' else '')).encode(); root=hashlib.sha256(b).hexdigest()
 assert r['root_sha256']==root,(n,r['root_sha256'],root)
 if r['status']=='ADMISSION_BOUND':
  # known root shape and bound literal occurrences; count independently per stored value occurrence
  def walk(x):return 1 if type(x)==int else 1+sum(walk(a) for a in x) if type(x)==list else 1+walk(x['case'][2])
  d=m.doc(program,pool,x);a=m.Meter(d)
  def vwalk(x):return 1 if type(x)==int else 1+sum(vwalk(y) for y in x) if type(x)==tuple else 1+vwalk(x.p)
  k=walk(x)+sum(vwalk(a.pool(s[1])) for de in program['definitions'].values() for s in de['sites'].values() if s[0]=='literal')
  assert k==r['walk_count'] and k>100000,(k,r['walk_count']);print(json.dumps(dict(n=n,status='ADMISSION_BOUND_MODEL',walk_count=k,matched=True)),flush=True);continue
 d=m.doc(program,pool,x);a=CacheMeter(d) if p.name=='0376' else m.Meter(d)
 try:
  o=a.run();got=o.j+(1 if o.ch=='game' else 0);q=dict(n=n,status='MODEL_RETURN',claim=got,W=a.W,C=a.C,E=a.E)
  assert all(q[k]==r[k] for k in ('status','claim','W','C','E')),(q,r)
 except m.WorkCap as ex:
  W,C,E,row,w,c=ex.args[0];q=dict(n=n,status='MODEL_WORK_CAP',paid_prefix_W=W,paid_prefix_C=C,E=E,next_quote=[w,c])
  assert all(q[k]==r[k] for k in ('status','paid_prefix_W','paid_prefix_C','E','next_quote')),(q,r)
 print(json.dumps(dict(q,matched=True)),flush=True)
