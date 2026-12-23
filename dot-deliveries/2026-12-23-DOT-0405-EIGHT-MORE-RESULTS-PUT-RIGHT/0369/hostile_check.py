"""Author-side independently selected malformed copies, no runtime fault injection."""
import json,copy,sys,pathlib,subprocess,hashlib
p=pathlib.Path(sys.argv[1]); w=p/'work/records';d=p/'delivery'
orig=next((p/'inputs/dot-deliveries').glob('*0347*/draw.py'))
def load(k):
 raw=(w/(k+'.jsonl')).read_bytes(); return list(map(json.loads,raw.splitlines())),raw
def pack(r):return ''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in r).encode()
def fault(name,key,edit,expect=True,mode='current'):
 r,b=load(key);edit(r);a=pack(r);assert a!=b
 return name,key,a,expect,mode
def formation(r,i,what,val):
 for f in r[i]['fragments']:
  z=f if f['phase']=='Stage' else f.get('publication',{}) if f['phase']=='Commit' else {}
  if what in z:
   if val=='MISSING':del z[what]
   else:z[what]=val
def setsub(r,i,k,v):r[i][k]=v
def stop(r,k,v):r[-2][k]=v
cases=[]
A='01-repeat-add';B='04-construction-cut';C='06-no-matching-rule';F='fresh-repeat-projection'
cases += [
 fault('changed debit',A,lambda r:setsub(r,3,'event_debit',[1,0])),
 fault('changed requested',A,lambda r:setsub(r,3,'requested',[1,0])),
 fault('negative settled',A,lambda r:setsub(r,3,'settled',[-1,0])),
 fault('bad visit',A,lambda r:setsub(r,3,'visit',99)),
 fault('missing middle paid event',A,lambda r:r.pop(3)),
 fault('swapped read',A,lambda r:r.__setitem__(slice(1,3),[r[2],r[1]])),
 fault('sample changed',A,lambda r:r[-1]['projection'].__setitem__('available',[1,1])),
 fault('current natural missing flag',A,lambda r:formation(r,3,'interned','MISSING')),
 fault('current hit flag nonboolean',A,lambda r:formation(r,6,'interned',1)),
 fault('hit marked new same name',A,lambda r:formation(r,6,'interned',False)),
 fault('hit unknown ordinal',A,lambda r:formation(r,6,'reference',['formed',99])),
 fault('new ordinal skipped',A,lambda r:formation(r,3,'reference',['formed',9])),
 fault('stage/commit flag disagreement',A,lambda r:next(f for f in r[6]['fragments'] if f['phase']=='Stage').__setitem__('interned',False)),
 fault('stage natural disagreement',A,lambda r:next(f for f in r[6]['fragments'] if f['phase']=='Stage').__setitem__('natural',13)),
 fault('changed stop deficit',B,lambda r:stop(r,'deficits',[0,5])),
 fault('extra price lane',B,lambda r:stop(r,'requested',[9,3,999])),
 fault('short deficit lane',B,lambda r:stop(r,'deficits',[0])),
 fault('bad stop kind',B,lambda r:r[-1]['projection'].__setitem__('result','5')),
 fault('missing rule line',C,lambda r:r.pop(-2)),
 fault('changed projected failure definition',C,lambda r:r[-1]['projection']['failure']['payload'].__setitem__('definition','bogus')),
 fault('result content lies beyond record checker',A,lambda r:r[-1]['projection'].__setitem__('result','fake'),False),
 fault('unmatched args content lies beyond record checker',C,lambda r:r[-1]['projection']['failure']['payload'].__setitem__('arguments',[99]),False),
 fault('future repeated natural name',F,lambda r:formation(r,6,'reference',['formed',1]),True,'fresh-candidate'),
 fault('future skipped natural name',F,lambda r:formation(r,6,'reference',['formed',9]),True,'fresh-candidate'),
 fault('future reinsert member',F,lambda r:next(f for f in r[3]['fragments'] if f['phase']=='Stage').__setitem__('interned',False),True,'fresh-candidate')]
for name,key,raw in [('missing LF',A,load(A)[1][:-1]),('bad JSON',A,b'{"a":'),('empty',A,b''),('joined',A,load(A)[1]*2),('duplicate member',A,load(A)[1].replace(b'"kind":',b'"kind":"private-event","kind":',1)),('wrong profile',A,load(A)[1].replace(b'a3b-pair',b'b4-pair')),('missing terminal',A,pack(load(A)[0][:-1]))]:
 cases.append((name,key,raw,True,'current'))
for key in (A,B,C,'05-refusal','08-jump','11-thousand'):
 cases.append(('healthy',key,load(key)[1],False,'current'))
cases.extend([('healthy future',F,load(F)[1],False,'fresh-candidate'),('future as current',F,load(F)[1],True,'current'),('current as future',A,load(A)[1],True,'fresh-candidate')])
tmp=p/'work/hostile.jsonl'
for name,key,raw,expect,mode in cases:
 tmp.write_bytes(raw)
 rec={'name':name,'base':key,'sha256':hashlib.sha256(raw).hexdigest(),'mode':mode,'expect_refuse':expect}
 for label,tool in [('old',orig),('peer',d/'peer-draw.py'),('ours',d/'draw.py')]:
  if mode!='current' and label!='ours':continue
  cmd=[sys.executable,'-B',str(tool),str(tmp),'--edition','E3','--provenance','synthetic']
  if label=='ours':cmd+=['--names',mode]
  r=subprocess.run(cmd,capture_output=True,timeout=20)
  rec[label]={'drawn':b'<svg' in r.stdout,'exit':r.returncode,'stderr':r.stderr.decode()[:120],'stdout_other':r.stdout.decode()[:120] if b'<svg' not in r.stdout else None}
 rec['match']=rec['ours']['drawn']!=expect
 print(json.dumps(rec,ensure_ascii=False),flush=True)
