"""Reduced-semantic mutation comparisons. Imports exact vetted capture function via AST.
No comparator top-level run or evaluator/source from any other card is imported."""
import ast,collections,csv,fcntl,hashlib,json,os,re,resource,selectors,signal,subprocess,tempfile,time,argparse,lzma
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('work',type=Path);a.add_argument('lock',type=Path);args=a.parse_args()
script=Path(__file__).with_name('compare.py');tree=ast.parse(script.read_text())
for n in tree.body:
 if isinstance(n,ast.FunctionDef) and n.name in ('limit','capture','summarize'):
  exec(compile(ast.Module(body=[n],type_ignores=[]),str(script),'exec'))
CAP=8*1024**2;ERR=1024**2;DEADLINE=15
sha=lambda b:hashlib.sha256(b).hexdigest()
w=args.work;t=w/'tree/compiler/m2/editions/E4/tests'
docs=[x+b'\n' for x in (t/'starts.jsonl').read_bytes().split(b'\n')[:-1]]
refs={(s['name'],s['observer']):s for s in map(json.loads,(w/'ref-set-public.jsonl').read_text().splitlines())}
models={(s['name'],s['observer']):s for s in map(json.loads,(w/'blind-set.jsonl').read_text().splitlines())}
faults=json.loads((w/'mutants/MUTANTS.json').read_text());result=[]
def fail(*_):raise TimeoutError('lock wait')
signal.signal(signal.SIGALRM,fail)
for fault in faults:
 fid=fault['id']; path=w/'mutants'/(fid+'.pl');assert sha(path.read_bytes())==fault['sha256']
 key={'public envelope':'public_sha','price':'paid','answer':'answer','projection':'projection_sha'}[fault['field']]
 tested=0;reply=None;miss=[]
 for i,data in enumerate(docs):
  d=json.loads(data);name=d['start']
  try: sites=[node for f in d['program']['definitions'].values() for node in f['sites'].values() if isinstance(node,list) and node]
  except (KeyError,TypeError,AttributeError): continue
  focus=fault['focus'];prims=[x[1] for x in sites if x[0]=='prim' and len(x)>1]
  if focus in ('divmod','shl','shr','xor') and focus not in prims:continue
  if focus=='wrong-kind' and not prims:continue
  if focus=='formation' and not (prims or any(x[0] in ('tuple','case','length') for x in sites)):continue
  if focus=='call' and not any(x[0]=='call' and len(x)>2 and isinstance(x[2],list) and len(x[2])>=2 for x in sites):continue
  for o in (['linked-exact'] if focus=='sample' else ['ordinary','linked-exact']):
   base=models.get((name,o));ref=refs.get((name,o))
   if not base or not ref or not base.get(key) or base.get(key)!=ref.get(key) or base['class']!=ref['class'] or base['exit']!=0:continue
   if focus=='construction' and ref['class']!='stop':continue
   with args.lock.open('rb') as lk:
    try:signal.alarm(180);fcntl.flock(lk,fcntl.LOCK_EX)
    except TimeoutError: miss.append([name,o,'lock']);continue
    finally:signal.alarm(0)
    try:
     with tempfile.NamedTemporaryFile() as inp:
      inp.write(data);inp.flush();code,out,pref,why=capture(['perl',str(path),inp.name,o],data);s=summarize(code,out,pref,why)
    finally:fcntl.flock(lk,fcntl.LOCK_UN)
   tested+=1
   if s['exit']==0 and not s['limit'] and s['class'] not in ['incomplete','report','refusal'] and s.get(key)!=ref.get(key):
    reply={'fault':fid,'test':name,'observer':o,'start_sha':sha(data),'field':key,'same_original_reference':True,'original':ref.get(key),'mutant':s.get(key),'mutant_record_sha':s['sha256'],'attempts':tested,'verdict':'DETECTED'}
    break
   if s['class']=='incomplete' or s['exit']!=0:miss.append([name,o,'incomplete'])
  if reply:break
 if not reply:reply={'fault':fid,'attempts':tested,'verdict':'NOT DETECTED IN COMPLETED ELIGIBLE PANEL','incomplete':len(miss)}
 result.append(reply);print(json.dumps(reply,separators=(',',':')),flush=True)
(w/'mutation-results.json').write_text(json.dumps(result,indent=2)+'\n')
