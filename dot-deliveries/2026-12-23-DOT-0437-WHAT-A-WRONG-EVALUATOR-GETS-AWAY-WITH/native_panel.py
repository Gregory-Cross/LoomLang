"""Replay only preselected cover documents against exact historical 0406 executable."""
import pathlib,json,hashlib,base64,subprocess,resource,fcntl,sys,time,os
from run import module,bounded,mutants,jline,read_docs
P=pathlib.Path(__file__).resolve().parent;Q=P.parent;root=Q.parent;exe=root/'q0406/build/evaluator';expected='a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09'
assert hashlib.sha256(exe.read_bytes()).hexdigest()==expected
cover=json.loads((P/'COVER.json').read_text());sel={(x['group'],x['id'])for x in cover['selected']}
model=module(compile(mutants.SRC,'model-mutant','exec'));out=P/'COVER-RECORDS.jsonl'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
with out.open('w')as f:
 for g,n,b,_ in read_docs()+[(x["group"],x["id"],base64.b64decode(x["raw"]),None) for x in map(json.loads,(P/"TARGETED.jsonl").open())]:
  if(g,n)not in sel:continue
  try:d=json.loads(b);key=str(d.get('batch','x'))+'/'+str(d.get('start','x'))
  except (ValueError,AttributeError):key='x/x'
  for o in('ordinary','linked-exact'):
   with (root/'loom-workshop-r5/build.lock').open('rb')as lock:
    fcntl.flock(lock,fcntl.LOCK_EX);r,_,own=bounded(model,b,o)
    try:
     z=subprocess.run([str(exe),key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=3,preexec_fn=cap)
     nr=[z.returncode,hashlib.sha256(z.stdout).hexdigest()];nb=z.stdout;err=z.stderr.decode('utf8','replace')
    except subprocess.TimeoutExpired:nr=['TIME',None];nb=b'';err=''
    fcntl.flock(lock,fcntl.LOCK_UN)
   # Raw strings encoded; newline/canonical bytes preserved even with non-UTF8 inputs.
   f.write(jline(dict(group=g,id=n,observer=o,model=list(r),reference=nr,model_base64=base64.b64encode(own or b'').decode(),reference_base64=base64.b64encode(nb).decode(),reference_stderr=err,matches=list(r)==nr)));f.flush()
print('cover reference',len(sel),'documents',flush=True)
