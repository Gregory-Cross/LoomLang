import pathlib,sys,json,hashlib,subprocess,os,shutil,time,fcntl,importlib.util
import mutations
q=pathlib.Path(sys.argv[1]).resolve();root=q.parent; src=q/'prepared/staged'; d=q/'delivery'; b=q/'mutbuild';prefix=root/'loom-workshop-r5/prefix';opt=prefix/'bin/ocamlopt'
sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(root/'loom-workshop-r5/build.lock','a')
def command(args,cap=20):
 return subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=b,timeout=cap,env={**os.environ,'PATH':str(prefix/'bin')+':'+os.environ['PATH']})
def cc(*args):
 p=command([str(opt),*args],60)
 if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace').replace(str(q),'card-local')[:500])
if not b.exists():
 shutil.copytree(q/'build',b)
 original=(src/'program.ml').read_text();new=original
 for i,x in mutations.DIRECT.items():
  if x is None:continue
  old,repl,_=x
  assert new.count(old)==1,(i,new.count(old))
  new=new.replace(old,repl)
 for needle in ['Json.add_to_buffer buffer record','Json.add_to_buffer b record']:
  assert new.count(needle)==1
  new=new.replace(needle,needle.rsplit(' ',1)[0]+' (Fault.apply record)')
 (b/'program.ml').write_text(new)
 (b/'fault.mli').write_text('val which : int\nval apply : Json.t -> Json.t\n')
 (b/'fault.ml').write_text('let which = 0\n'+mutations.code())
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  cc('-c','fault.mli');cc('-opaque','-c','fault.ml')
  for m in ['program','admission','driver']:cc('-open','Compat','-c',m+'.ml')
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 (d/'PROGRAM-VARIANT.sha256').write_text(sha(new.encode())+'\n')
 (d/'program.patch').write_text(''.join(__import__('difflib').unified_diff(original.splitlines(True),new.splitlines(True),fromfile='staged/program.ml',tofile='mutation/program.ml')))
# exact sealed comparison functions, read-only
p=q/'inputs/compiler/m2/editions/E3/tests/run.py'
spec=importlib.util.spec_from_file_location('sealed',p);suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(suite);data=suite.load()
def run_one(r,observer):
 raw=data['documents'][r['name']]
 if raw.endswith(b'\n'):raw=raw[:-1]
 got=suite.ask_evaluator(str(b/'mutant'),raw,observer)
 want=r['answers'][observer];words=suite.due_words(want)
 try:wrong=suite.judge(want,data['records'].get((r['name'],observer)),got,words,[])
 except Exception as e:wrong=type(e).__name__
 code,stdout,message=got
 ending=suite.ending(*got)
 status='INCOMPLETE' if code in ('none',-9,-15) or ending=='no whole record' and code==0 else ('DIFFERENT' if wrong else 'EQUAL')
 return status,sha(stdout),len(stdout),str(code),sha(message.encode()),ending
donepath=d/'TESTS.jsonl'
done={json.loads(x)['id'] for x in donepath.read_text().splitlines()} if donepath.exists() else set()
starts=time.monotonic()
# Each mutant built under shared lock; tests serialized but lightweight, release per doc batch.
for n in range(71):
 if n in done:continue
 if time.monotonic()-starts>480:break
 began=time.monotonic();row={'id':n};counts={};cd=[]
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  fault=('let which = '+str(n)+'\n'+mutations.code());(b/'fault.ml').write_text(fault)
  cc('-opaque','-c','fault.ml')
  cc('-o','mutant','compat.cmx','nat.cmx','json.cmx','json_in.cmx','probe_switch.cmx','core.cmx','resolved_graph.cmx','arithmetic.cmx','fault.cmx','program.cmx','admission.cmx','driver.cmx')
  row.update(fault_source_sha256=sha(fault.encode()),image_sha256=sha((b/'mutant').read_bytes()),program_sha256=sha((b/'program.ml').read_bytes()))
 except (RuntimeError,subprocess.TimeoutExpired) as e:row['build_error']=str(e)[:500]
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 if 'image_sha256' in row:
  # Bound run.py each subprocess uses 20s; per-mutant independent 40s cap,
  # not allowed to call a partial tally a complete panel.
  hashes=hashlib.sha256();wrongdocs=[];allrows=[]
  for r in data['expected']:
   if time.monotonic()-began>40:break
   bad=False;incomplete=False
   for observer in suite.OBSERVERS:
    status, h, size, code, msg,ending=run_one(r,observer)
    counts[status]=counts.get(status,0)+1;bad |= status=='DIFFERENT';incomplete |= status=='INCOMPLETE'
    hashes.update(json.dumps([r['name'],observer,status,h,size,code,msg,ending],separators=(',',':')).encode()+b'\n')
   allrows.append(r['name'])
   if bad:wrongdocs.append(r['name'])
  row.update(documents_run=len(allrows),observers=sum(counts.values()),counts=counts,different_documents=len(wrongdocs),first_different=next(iter(wrongdocs),None),all_observation_hash=hashes.hexdigest(),different_names=wrongdocs)
 row['seconds']=time.monotonic()-began
 with donepath.open('a') as f:f.write(json.dumps(row)+'\n')
 print(n,row.get('documents_run'),row.get('counts'),round(row['seconds'],2),row.get('build_error',''),flush=True)
