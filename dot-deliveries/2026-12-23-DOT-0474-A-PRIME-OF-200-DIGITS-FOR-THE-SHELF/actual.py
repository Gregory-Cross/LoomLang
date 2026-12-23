"""Bound Linux base reference and base compiler intake. Public summary only."""
import pathlib,subprocess,resource,hashlib,json,time,tempfile,fcntl,threading,sys
q=pathlib.Path(__file__).resolve().parent.parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
sys.path.insert(0,str(q/'inputs/compiler/m2/machine'))
import a1_emit
def actual(name,cap):
 raw=(q/'starts'/(name+'.json')).read_bytes();d=json.loads(raw);h=hashlib.sha256();nb=lines=0;tail=b'';t=time.monotonic();expired=False
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(raw);inp.seek(0)
  p=subprocess.Popen([str(q/'native-build/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=err)
  def kill():
   nonlocal expired
   expired=True
   try:p.kill()
   except ProcessLookupError:pass
  timer=threading.Timer(cap,kill);timer.start()
  while True:
   b=p.stdout.read(65536)
   if not b:break
   h.update(b);nb+=len(b);lines+=b.count(b'\n');tail=(tail+b)[-4_000_000:]
  rc=p.wait();timer.cancel()
  err.seek(0);eb=err.read();errhash=hashlib.sha256(eb).hexdigest()
 r=dict(name=name,cap=cap,exit=rc,timed_out=expired,sha256=h.hexdigest(),bytes=nb,lines=lines,seconds=round(time.monotonic()-t,6),input_sha256=hashlib.sha256(raw).hexdigest(),stderr_sha256=errhash,stderr_bytes=len(eb),terminal_status='NO_TERMINAL',public_result=None)
 for line in tail.splitlines():
  try:x=json.loads(line)
  except ValueError:continue
  if x.get('kind')=='public-projection':r['terminal_status']='PUBLIC_PROJECTION';r['public_result']=x['projection'].get('result')
  elif x.get('kind')=='pre-entry':r['terminal_status']='PRE_ENTRY';r['public_refusal_cause']=x.get('report',{}).get('cause')
  elif 'committed_pair' in x:r['observed_paid_totals']=x['committed_pair'];r['observed_paid_event_count']=x.get('committed_prefix_after')
 try:
  a1_emit.emit(raw,'production');r['compiler_intake']='EMITTED_NOT_BUILT'
 except Exception as e:
  # Only public static refusal reason if known, otherwise exception type and hash.
  reason=str(e);r['compiler_intake']='REFUSED';r['compiler_reason_type']=type(e).__name__;r['compiler_reason_sha256']=hashlib.sha256(reason.encode()).hexdigest()
  if reason in ('analysis not supported yet',):r['compiler_reason']=reason
 return r
for row in map(json.loads,open(q/'delivery/MODEL.jsonl')):
 name=row['name'];cap=600 if name in ('prime-50digits','prime-100digits','prime-200digits') else 30
 with (q.parent/'loom-workshop-r5/build.lock').open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  print(json.dumps(actual(name,cap),separators=(',',':')),flush=True)
