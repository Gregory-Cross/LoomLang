"""Explicitly natural-only fast path; unsuitable without proved sort."""
import importlib.util,json,collections,sys
from pathlib import Path
p=Path(__file__).resolve().parent/'r1-small-mul.py'
sp=importlib.util.spec_from_file_location('small_mul',p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
D=p.parent
def rewrite():
 f=m.defs['mul'];sites=f['sites'];root=sites[f['root']];assert root[0]=='case_of'
 for j,n in root[3]:
  sites[n]=['literal','0'] if j==0 else ['local','mul.y']
 def children(a):
  op=a[0]
  if op in ('literal','local'):return []
  if op in ('call','prim'):return a[2]
  if op=='case_of':return [a[1]]+[x[1]for x in a[3]]+([a[4]]if a[4]is not None else [])
  raise ValueError(a)
 done=set();pending=[f['root']]
 while pending:
  x=pending.pop()
  if x in done:continue
  done.add(x);pending+=children(sites[x])
 for k in set(sites)-done:del sites[k]
def model():
 rewrite();out=[];plan=[];by=collections.defaultdict(lambda:[0,0,0])
 for q in map(json.loads,(D/'R1-SMALL-MUL-COMPARISON.jsonl').open()):
  k='trusted-'+q['key'];d=m.doc(q['x'],q['y'],k);a=m.Meter(d);v=a.run();assert v==q['x']*q['y']
  body=[a.W-11,a.C,a.E-7];s=by[q['card']+'/'+q['source']]
  for i,t in enumerate(body):s[i]+=t
  d['grant']={'W':a.W,'C':a.C}
  plan.append(dict(key=k,doc=d,expected=v,paid=[a.W,a.C],events=a.E))
  out.append(dict(q, trusted_E3=body))
 # Outside-domain control: if caller falsely claims y natural, the zero
 # shortcut returns 0 instead of old guarded none. Not an acceptable
 # implementation of the full-domain arithmetic function.
 d=m.doc(0,(),'trusted-outside-domain');a=m.Meter(d);assert a.run()==0
 d['grant']={'W':a.W,'C':a.C};plan.append(dict(key='trusted-outside-domain',doc=d,expected=0,paid=[a.W,a.C],events=a.E))
 totals=json.load(open(D/'R1-SMALL-MUL-STARTS.json'))
 old={r['card']+'/'+r['key']:r for r in map(json.loads,(D/'REWRITE-CASES.jsonl').open())if r['multiply']}
 for k,u in totals.items():
  u['trusted_E3']=[a-b+c for a,b,c in zip(u['old'],old[k]['removed'],by[k])]
 (D/'R1-TRUSTED-PROGRAM.json').write_bytes(m.enc(m.program))
 (D/'R1-TRUSTED-COMPARISON.jsonl').write_bytes(b''.join(m.enc(x)for x in out))
 (D/'R1-TRUSTED-STARTS.json').write_bytes(m.enc(totals))
 (D/'R1-TRUSTED-PLAN.jsonl').write_bytes(b''.join(m.enc(x)for x in plan))
 print('52 natural starts + one outside-domain control',totals)
def native():
 # Use same exact native runner in a separate staging folder, without
 # modifying its existing files. Here copy function is scoped to path
 # arguments by replacing D in module globals and copying binding/plan.
 import shutil
 x=D/'trusted-native';x.mkdir(exist_ok=True)
 shutil.copyfile(D/'R1-BINARY-BINDINGS.json',x/'R1-BINARY-BINDINGS.json')
 shutil.copyfile(D/'R1-TRUSTED-PLAN.jsonl',x/'R1-SMALL-MUL-PLAN.jsonl')
 m.D=x;m.native()
if __name__=='__main__':model()if sys.argv[1]=='model'else native()
