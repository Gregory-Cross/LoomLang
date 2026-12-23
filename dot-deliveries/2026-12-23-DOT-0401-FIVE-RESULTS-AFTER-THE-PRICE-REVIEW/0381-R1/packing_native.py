from packing import *
import subprocess,tempfile,fcntl,time
ROOT=pathlib.Path('../../..');EXE=ROOT/'q0373/build-draft/build2/evaluator'
assert hashlib.sha256(EXE.read_bytes()).hexdigest()==json.load(open('PROVENANCE.json'))['binary_sha256']
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
seen=set()
for t,i,n,v in draw():
 if t!=4 or n in seen:continue
 seen.add(n)
 for bit in [True,False]:
  d=graph(n,bit);pred=eval_(d,v,'old');key=f'pack-{n}-'+('bit'if bit else'arithmetic')
  doc=start(d,v,key,4,pred['W'],pred['C']);doc['batch']='DOT0401'
  b=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode()
  with tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e,(ROOT/'loom-workshop-r5/build.lock').open('rb')as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic();r=None;fault=None
   try:r=subprocess.run([str(EXE.resolve()),'DOT0401/'+key,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=5,preexec_fn=lim).returncode
   except subprocess.TimeoutExpired:fault='timeout'
   wall=time.monotonic()-t;o.seek(0);raw=o.read();e.seek(0);err=e.read()
  z=dict(key=key,v=v,pred=pred,exit=r,fault=fault,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),input_sha256=hashlib.sha256(b).hexdigest(),stderr=err[:400].decode(errors='replace'),wall=round(wall,6),complete=False)
  if r==0 and not err and len(raw)<8000001 and raw.endswith(b'\n'):
   records=list(map(json.loads,raw.splitlines()));events=[a for a in records if a['kind']=='private-event'];paid=[sum(a['event_debit'][k]for a in events)for k in (0,1)];p=records[-1]['projection'];actual=p['result'];want='⟨'+','.join(map(str,v))+'⟩';z.update(paid=paid,E=len(events),result=actual,complete=True,match=actual==want and [*paid,len(events)]==[pred[k]for k in ('W','C','E')])
  elif len(raw)>=8000001:z['fault']='stream-cap'
  print(json.dumps(z,ensure_ascii=False),flush=True)
