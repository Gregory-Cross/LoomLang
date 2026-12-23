"""Bound source decoding, capture of small new starts, strict translation; no checker imports."""
from pathlib import Path
import json,base64,gzip,hashlib,sys,fcntl,resource,time,subprocess,tempfile
Q=Path(__file__).resolve().parents[1];W=Q/'work';D=Q/'delivery';I=Q/'inputs'
A=next(I.rglob('2026-12-22-DOT-0307-NAMES-BY-ORDER-AS-EXPECTED-RECORDS'));B=next(I.rglob('2026-12-23-DOT-0333-TESTS-OF-RULE-SELECTION'))
sys.path.insert(0,str(A));from forward import forward
S=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
b64=lambda b:base64.b64encode(b).decode()
def arc(n):
 meta=json.loads((B/'ARCHIVE-INDEX.json').read_text())[n];out=[]
 for c in meta['chunks']:
  r=(B/c['path']).read_bytes();assert S(r)==c['sha256'] and len(r)==c['bytes']
  d=gzip.decompress(base64.b64decode(r));assert S(d)==c['raw_sha256'] and len(d)==c['raw_bytes'] and d.count(b'\n')==c['rows'];out.append(d)
 raw=b''.join(out);assert S(raw)==meta['raw_sha256'] and len(raw)==meta['raw_bytes'];return list(map(json.loads,raw.splitlines()))
def sl(x):
 b=(A/x['file']).read_bytes()[x['offset']:x['offset']+x['bytes']];assert S(b)==x['sha256'] and len(b)==x['bytes'];return b
def doc(name,op,args=(),grant=(100,20),hook=None):
 pool={'zero':0,'one':1,'two':2,'seven':7,'empty':['tuple',[]],'pair':['tuple',['one','two']],'none':['case','option',2,0,'empty']}
 sites={f'a{i}':['literal',a] for i,a in enumerate(args)}
 ps=list(sites)
 if op in ['add','sub','compare']:sites['r']=['prim',op,ps]
 elif op=='get':sites['r']=['get',*ps]
 elif op=='length':sites['r']=['length',ps[0]]
 elif op=='tuple':sites['r']=['tuple',ps]
 elif op=='case':sites['r']=['case','q',1,ps[0]]
 elif op=='literal':sites['r']=['literal','one']
 elif op=='local':sites['r']=['local','main.x']
 elif op=='call':sites['r']=['call','f',ps]
 elif op=='let':sites={'a0':['literal','one'],'b':['local','main.r'],'r':['let','a0','b']}
 else:raise ValueError(op)
 root={'parameters':['x'],'sites':sites,'root':'r'}
 defs={'main':root}
 if op=='call':defs['f']={'parameters':['y'],'sites':{'s':['local','f.y']},'root':'s'}
 d={'batch':'DOT0336','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':{'selection':['main','r',1],'after':hook,'cause':'timer'} if hook else 'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'one'},'offered':['h'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[['q',2]],'program':{'entry':'main','definitions':defs},'selection':['main','r',1] if op!='let' else ['main','b',1],'builtin_pool':['empty','none','pair']}
 return enc(d)
def supplemental():
 specs=[('add',('one','seven')),('add',('pair','one')),('sub',('one','seven')),('sub',('seven','one')),('sub',('none','one')),('compare',('one','seven')),('compare',('one','one')),('compare',('pair','one')),('get',('pair','one')),('get',('pair','seven')),('get',('one','one')),('length',('pair',)),('length',('one',)),('tuple',('one','two')),('tuple',()),('case',('one',)),('literal',()),('local',()),('call',('one',)),('let',())]
 rows=[(f'S{i:02}-{op}',doc(f'S{i:02}-{op}',op,a)) for i,(op,a) in enumerate(specs,1)]
 for k,g in [('W',(3,20)),('C',(100,0)),('WC',(3,0))]:rows.append(('S-cut-'+k,doc('S-cut-'+k,'tuple',('one','two'),g)))
 for h in ['before-quote','hold','commit']:rows.append(('S-stop-'+h,doc('S-stop-'+h,'add',('one','seven'),hook=h)))
 return rows
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(2_000_001,2_000_001));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture():
 exe=Q.parent/'workshop-base3332/build/evaluator';assert S(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 inputs=supplemental();(D/'SUPPLEMENT-FREEZE.jsonl').write_bytes(b''.join(enc({'id':i,'doc_b64':b64(b),'sha256':S(b)}) for i,b in inputs))
 (D/'SUPPLEMENT-FREEZE.sha256').write_text(S((D/'SUPPLEMENT-FREEZE.jsonl').read_bytes())+'  SUPPLEMENT-FREEZE.jsonl\n')
 lock=(Q.parent/'loom-workshop-r5/build.lock').open('a');out=[];active=0
 for i,b in inputs:
  for observer in ('ordinary','linked-exact'):
   fcntl.flock(lock,fcntl.LOCK_EX);tic=time.monotonic()
   with tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr:
    try:p=subprocess.run([str(exe),'DOT0336/'+i,observer,'program-stdin',str(len(b))],input=b,stdout=stdout,stderr=stderr,timeout=4,preexec_fn=limit);code=p.returncode
    except subprocess.TimeoutExpired:code=None
    n=stdout.tell();m=stderr.tell();stdout.seek(0);stderr.seek(0);raw=stdout.read();err=stderr.read()
   active+=time.monotonic()-tic;fcntl.flock(lock,fcntl.LOCK_UN)
   out.append(dict(id=i,observer=observer,doc_b64=b64(b),stdout_b64=b64(raw),stderr_b64=b64(err),exit=code,capped=n>2000000 or m>2000000,wall_s=round(time.monotonic()-tic,6)))
   if active>180:raise RuntimeError('active budget')
 (W/'supplement-native.jsonl').write_bytes(b''.join(enc(x) for x in out));print('SUPPLEMENT',len(out),'active',active)
def assemble():
 pos=[];skip=[]
 def add(id,b,old,obs,source,expected=None):
  d=json.loads(b)
  if d['context']['descriptors']['canonical']!='K0' or d['context']['descriptors']['hash']!='H0':skip.append([id,'labels']);return
  try:
   r,stats=forward(old,d)
   if expected is not None:assert r==expected
   if b'interned' in r:raise ValueError('interned remains')
   rows=list(map(json.loads,r.splitlines()))
   if any(x.get('observer')!=obs for x in rows):raise ValueError('observer')
   pos.append(dict(id=id,source=source,doc_b64=b64(b),record_b64=b64(r),observer=obs,doc_sha256=S(b),record_sha256=S(r),old_sha256=S(old),formation_count=stats['formation_count']))
  except Exception as e:skip.append([id,type(e).__name__,str(e)[:500]])
 for i,x in enumerate(json.loads((A/'EXPECTED-INDEX.json').read_text())):add('N'+str(i+1).zfill(3),sl(x['start_bytes']),sl(x['old']),x['observer'],'0307',sl(x['expected']))
 docs={x['id']:base64.b64decode(x['raw_b64']) for x in arc('starts-bank.jsonl')}
 for x in arc('captures-bank.jsonl'):
  b=docs[x['id']];old=base64.b64decode(x['stdout_b64']);assert S(b)==x['doc_sha'] and S(old)==x['stdout_sha']
  id='R-'+x['id']+'-'+x['observer']
  if x['exit']!=0 or x['incomplete'] or not old:skip.append([id,'not complete old record']);continue
  add(id,b,old,x['observer'],'0333')
 for x in map(json.loads,(W/'supplement-native.jsonl').read_bytes().splitlines()):
  id=x['id']+'-'+x['observer']
  if x['exit']!=0 or x['capped']:skip.append([id,'supplement incomplete']);continue
  add(id,base64.b64decode(x['doc_b64']),base64.b64decode(x['stdout_b64']),x['observer'],'new Linux old-record capture')
 (W/'positive.jsonl').write_bytes(b''.join(enc(x) for x in pos));(D/'POSITIVE-SKIPS.json').write_text(json.dumps(skip,indent=2)+'\n')
 print('POSITIVES',len(pos),'skips',len(skip))
if __name__=='__main__':capture();assemble()
