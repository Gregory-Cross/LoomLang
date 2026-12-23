import pathlib,sys,json,hashlib,subprocess,os,shutil,time,fcntl,importlib.util,resource,io
from reader import Reader
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
q=pathlib.Path(sys.argv[1]).resolve();root=q.parent;src=q/'prepared/staged';b=q/'mutbuild';prefix=root/'loom-workshop-r5/prefix';opt=prefix/'bin/ocamlopt';prior=next((q/'inputs/dot-deliveries').glob('*0483*'))
sys.path.insert(0,str(prior));import mutations
s=importlib.util.spec_from_file_location('sealed',q/'inputs/compiler/m2/editions/E3/tests/run.py');suite=importlib.util.module_from_spec(s);s.loader.exec_module(suite);data=suite.load()
sha=lambda b:hashlib.sha256(b).hexdigest()
def cc(*args):
 p=subprocess.run([str(opt),*args],cwd=b,timeout=30,env={**os.environ,'PATH':str(prefix/'bin')+':'+os.environ['PATH']},capture_output=True)
 assert p.returncode==0,'compile failure'
lock=open(root/'loom-workshop-r5/build.lock','a')
shutil.copytree(q/'build',b)
new=(src/'program.ml').read_text()
for i,x in mutations.DIRECT.items():
 if x is None:continue
 old,repl,_=x;assert new.count(old)==1;new=new.replace(old,repl)
for needle in ['Json.add_to_buffer buffer record','Json.add_to_buffer b record']:
 assert new.count(needle)==1;new=new.replace(needle,needle.rsplit(' ',1)[0]+' (Fault.apply record)')
assert sha(new.encode())==(prior/'PROGRAM-VARIANT.sha256').read_text().strip()
(b/'program.ml').write_text(new);(b/'fault.mli').write_text('val which : int\nval apply : Json.t -> Json.t\n');(b/'fault.ml').write_text('let which = 0\n'+mutations.code())
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 cc('-c','fault.mli');cc('-opaque','-c','fault.ml')
 for m in ['program','admission','driver']:cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
t=time.monotonic()
for x in map(json.loads,(prior/'TESTS.jsonl').read_text().splitlines()):
 n=x['id'];name=x.get('first_different')
 if not name or n==0 or time.monotonic()-t>180:continue
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  fault='let which = '+str(n)+'\n'+mutations.code();assert sha(fault.encode())==x['fault_source_sha256'];(b/'fault.ml').write_text(fault);cc('-opaque','-c','fault.ml')
  cc('-o','mutant','compat.cmx','nat.cmx','json.cmx','json_in.cmx','probe_switch.cmx','core.cmx','resolved_graph.cmx','arithmetic.cmx','fault.cmx','program.cmx','admission.cmx','driver.cmx')
  assert sha((b/'mutant').read_bytes())==x['image_sha256']
  for obs in suite.OBSERVERS:
   raw=data['documents'][name].removesuffix(b'\n');got=suite.ask_evaluator(str(b/'mutant'),raw,obs); want=data['records'].get((name,obs))
   if got[1]!=want:break
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 r=Reader().run(io.BytesIO(got[1]))
 print(json.dumps(dict(id=n,document=name,observer=obs,exit=got[0],actual=sha(got[1]),different=got[1]!=want,reader=r)),flush=True)
