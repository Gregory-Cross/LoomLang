from panel import *
import pathlib,subprocess,tempfile,fcntl
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001))
exe=pathlib.Path('../../q0373/build-draft/build2/evaluator').resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7'
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
for t,i,n,v in draw():
 if i>=2:continue
 for arm,en in list(arms())[:2]:
  d,m=run(t,i,n,v,arm,en);b=(json.dumps(d,separators=(',',':'))+'\n').encode()
  with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e,pathlib.Path('../../loom-workshop-r5/build.lock').open('rb') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:r=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=5).returncode
   except subprocess.TimeoutExpired:r=None
   o.seek(0);raw=o.read();e.seek(0);err=e.read()
  z={'task':t,'i':i,'n':n,'arm':arm,'model':m,'exit':r,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'stderr':err.decode(errors='replace'),'start_sha256':hashlib.sha256(b).hexdigest()}
  if r==0 and not err:
   rows=list(map(json.loads,raw.splitlines()));ev=[q for q in rows if q.get('kind')=='private-event'];p=rows[-1]['projection'];wc=[sum(q['event_debit'][k] for q in ev) for k in (0,1)];got=p.get('result');wanted=oracle(t,n,v);expected=wanted if type(wanted)==int else show(wanted)
   z.update(actual=got,paid=wc,E=len(ev),status='match' if (wc,len(ev),got)==([m['W'],m['C']],m['E'],expected) else 'difference')
  else:z['status']='cap' if len(raw)>=8000001 else 'timeout' if r is None else 'abnormal'
  print(json.dumps(z,ensure_ascii=False,separators=(',',':')),flush=True)
