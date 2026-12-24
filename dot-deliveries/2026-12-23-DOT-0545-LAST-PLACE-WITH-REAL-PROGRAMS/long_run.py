'''Streaming native/reference long mutual-call ring. Uses exact bound ring generator only, isolated lab Linux runner; no raw output persisted.'''
import pathlib,sys,os,json,subprocess,threading,time,hashlib,resource,signal
q=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(q/'inputs/cloud-deliveries/2026-12-23-last-place-final/tools'));import lab_linux as lab
sys.modules['lab']=lab;import long as generator

def stream(argv,data,env,pass_fds=(),seconds=180,ref=False,livefd=None):
 start=time.monotonic();peak=0;tail=b'';h=hashlib.sha256();err=hashlib.sha256();n=0;en=0;timed=False
 kw={'preexec_fn':lambda:resource.setrlimit(resource.RLIMIT_STACK,(resource.RLIM_INFINITY,resource.RLIM_INFINITY))} if ref else {}
 p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,pass_fds=pass_fds,start_new_session=True,**kw)
 for fd in pass_fds:os.close(fd)
 def feed():
  try:p.stdin.write(data);p.stdin.close()
  except BrokenPipeError:pass
 def errors():
  nonlocal en
  for x in iter(lambda:p.stderr.read(65536),b''):err.update(x);en+=len(x)
 def expire():
  nonlocal timed
  if p.poll() is None:
   timed=True
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
 fs=threading.Thread(target=feed);es=threading.Thread(target=errors);fs.start();es.start();timer=threading.Timer(seconds,expire);timer.start()
 for x in iter(lambda:p.stdout.read(1<<20),b''):
  h.update(x);n+=len(x);tail=(tail+x)[-65536:]
  try:peak=max(peak,next(int(l.split()[1]) for l in pathlib.Path('/proc/%s/status'%p.pid).read_text().splitlines() if l.startswith('VmHWM')))
  except (OSError,StopIteration):pass
 rc=p.wait();timer.cancel();fs.join();es.join();summary=None
 if rc==0:
  try:
   z=json.loads(tail.splitlines()[-1]);p0=z.get('projection',{});summary={k:p0[k] for k in ('result','stop','failure') if k in p0};assert z.get('kind')=='public-projection'
  except (ValueError,KeyError,AssertionError,IndexError):summary=None
 live=None
 if livefd is not None:
  try:live=json.loads(os.read(livefd,1<<16) or b'null')
  except ValueError:pass
  os.close(livefd)
 return {'exit':rc,'timeout':timed,'seconds':round(time.monotonic()-start,3),'stdout_bytes':n,'stdout_sha256':h.hexdigest(),'stderr_bytes':en,'stderr_sha256':err.hexdigest(),'peak_kb_sampled':peak,'ending':summary,'balanced':lab.balanced(live) if livefd is not None else None}

n=int(sys.argv[1]);raw=lab.data_of(generator.ring(2,n));at=lab.image(lab.texts(raw),lab.WORK/'long-active');offer=lab.a1_emit.prepare(raw,'ordinary')[1];r1,w1=os.pipe();r2,w2=os.pipe()
try:
 a=stream([str(at)],offer,dict(LOOM_M1_READY=str(w1),LOOM_M2_LIVE=str(w2),LOOM_M2_CHALLENGE='0'*32),(w1,w2),seconds=180,livefd=r2);os.close(r1)
 b=stream([os.environ['EVAL'],'LP/'+json.loads(raw)['start'],'ordinary','program-stdin',str(len(raw))],raw,{},seconds=180,ref=True)
 print(json.dumps({'turns':n,'native':a,'reference':b,'exact':a['exit']==b['exit']==0 and a['stdout_sha256']==b['stdout_sha256'] and a['stdout_bytes']==b['stdout_bytes'] and a['ending'] is not None and b['ending'] is not None and a['balanced']},indent=2))
finally:at.unlink(missing_ok=True)
