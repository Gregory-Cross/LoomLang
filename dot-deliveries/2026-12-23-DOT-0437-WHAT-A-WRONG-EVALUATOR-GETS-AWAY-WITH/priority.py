"""One short final slot: residual observer outputs + eight cover docs own and historical reference."""
import pathlib,json,hashlib,base64,subprocess,resource,sys,time,importlib.util
from run import P,module,bounded,mutants,jline,read_docs
from reader_faults import hit
spec=importlib.util.spec_from_file_location('reader_mutate',P/'reader-mutate.py');rm=importlib.util.module_from_spec(spec);spec.loader.exec_module(rm)
Q=P.parent;root=Q.parent;exe=root/'q0406/build/evaluator';expected='a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09'
assert hashlib.sha256(exe.read_bytes()).hexdigest()==expected
D=read_docs()+[(x["group"],x["id"],base64.b64decode(x["raw"]),None)for x in map(json.loads,(P/'TARGETED.jsonl').open())];docs={(g,n):b for g,n,b,_ in D};model=module(compile(mutants.SRC,'model-mutant','exec'))
C=json.loads((P/'COVER.json').read_text())['selected'];un=json.loads((P/'READER-ARCHIVE-SUMMARY.json').read_text())['unavailable']
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
with (P/'PRIORITY-READER.jsonl').open('w')as f,(P/'COVER-RECORDS.jsonl').open('w')as z:
 # prioritize eight chosen documents, two observers each.
 for x in C:
  g,n=x['group'],x['id'];b=docs[g,n]
  try:d=json.loads(b);key=str(d.get('batch','x'))+'/'+str(d.get('start','x'))
  except (ValueError,AttributeError):key='x/x'
  for o in('ordinary','linked-exact'):
   r,_,rec=bounded(model,b,o)
   try:
    p=subprocess.run([str(exe),key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=2,preexec_fn=cap)
    nr=[p.returncode,hashlib.sha256(p.stdout).hexdigest()];nb=p.stdout;err=p.stderr.decode('utf8','replace')
   except subprocess.TimeoutExpired:nr=['TIME',None];nb=b'';err=''
   z.write(jline(dict(group=g,id=n,observer=o,model=list(r),reference=nr,model_base64=base64.b64encode(rec or b'').decode(),reference_base64=base64.b64encode(nb).decode(),reference_stderr=err,matches=list(r)==nr)));z.flush()
   hs=[]
   if type(r[0])is int:
    for a in sorted(hit(b,o,r[0],rec)):
     rr,rb=rm.change(a,b,o,r[0],rec)
     if (rr,rb)!=(r[0],rec):hs.append(dict(fault=a,after=[rr,hashlib.sha256(rb).hexdigest()]))
   f.write(jline(dict(group=g,id=n,observer=o,outcome=r,hits=hs)));f.flush()
 for g,n,o in un:
  b=docs[g,n];r,_,rec=bounded(model,b,o);hs=[]
  if type(r[0])is int:
   for a in sorted(hit(b,o,r[0],rec)):
    rr,rb=rm.change(a,b,o,r[0],rec)
    if (rr,rb)!=(r[0],rec):hs.append(dict(fault=a,after=[rr,hashlib.sha256(rb).hexdigest()]))
  f.write(jline(dict(group=g,id=n,observer=o,outcome=r,hits=hs)));f.flush()
print('priority rows',16+len(un))
