"""446 exact reference repeats only. Invoke from q0446; output JSONL to stdout."""
import hashlib,json,pathlib,os,resource,subprocess,sys,threading,time,tempfile,fcntl
q=pathlib.Path('.').resolve(); d=q/'inputs/dot-deliveries'
assert q.name=='q0446'
res=q/'native-build/evaluator'
def sha(x):return hashlib.sha256(x).hexdigest()
assert sha(res.read_bytes())=='0eecc881f264794738ca3839abd544d812991d2c64ffaee5455f4b093035fcbb'
D=next(d.glob('*-0435-*')); E=next(d.glob('*-0436-*')); N=next(d.glob('*-0444-*'))
def rows(f):return [json.loads(l) for l in f.read_text().splitlines()]
models=[x for f in ('RESULTS.jsonl','SUPPLEMENT.jsonl') for x in rows(D/f) if x['profile']=='a4-pair']
models.sort(key=lambda x:x['events']); hist={x['name']:x for x in rows(E/'CERTS.jsonl')}
panel=[]
for m in models[:3]:
 n=m['name'];p=D/'starts'/(n+'-a4-pair.json'); assert sha(p.read_bytes())==m['start_sha256']
 panel.append((n,p,hist[n]['record_sha256'],hist[n]['bytes'],hist[n]['exit']))
for n in ('check_sqrt23','check_sqrt23003','check_sqrt23004'):
 h=next(x for x in rows(N/'NATIVE.jsonl') if x['case']==n);p=N/'starts'/(n+'.json')
 panel.append((n,p,h['sha256'],h['bytes'],h['exit']))
if '--reader' in sys.argv: panel=panel[::2];repeat=1
else:repeat=3
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
started=time.monotonic()
for name,p,expected,nbytes,exit_expected in panel:
 raw=p.read_bytes();doc=json.loads(raw)
 for rep in range(repeat):
  if time.monotonic()-started>=60:print(json.dumps({'name':name,'rep':rep+1,'status':'NOT RUN aggregate deadline'}),flush=True);continue
  with tempfile.TemporaryFile() as e:
   t=time.monotonic();h=hashlib.sha256();nb=lines=0;terminal=False;timed=[False];W=C=E=0
   proc=subprocess.Popen([str(res),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=e)
   def kill():
    timed[0]=True
    try:proc.kill()
    except ProcessLookupError:pass
   timer=threading.Timer(8,kill);timer.start()
   try:proc.stdin.write(raw);proc.stdin.close()
   except BrokenPipeError:pass
   for l in proc.stdout:
    h.update(l);nb+=len(l);lines+=1
    try:r=json.loads(l)
    except ValueError:continue
    if r.get('kind')=='private-event':W,C=r.get('committed_pair',[W,C]);E=r.get('committed_prefix_after',E)
    if r.get('kind')=='public-projection':terminal=True
   pid,status,usage=os.wait4(proc.pid,0);proc.returncode=rc=os.waitstatus_to_exitcode(status);timer.cancel();e.seek(0);err=e.read()
  print(json.dumps(dict(name=name,rep=rep+1,input_sha256=sha(raw),exit=rc,bytes=nb,lines=lines,sha256=h.hexdigest(),historical_sha256=expected,historical_bytes=nbytes,terminal=terminal,timeout=timed[0],W=W,C=C,E=E,peak_rss_kib=usage.ru_maxrss,seconds=time.monotonic()-t,cpu_user=usage.ru_utime,cpu_sys=usage.ru_stime,stderr_bytes=len(err),stderr_sha256=sha(err),stderr_head=err[:200].decode('utf8','backslashreplace'),match=(not timed[0] and terminal and not err and rc==exit_expected==0 and expected==h.hexdigest() and nb==nbytes))),flush=True)
