import pathlib,sys,json,hashlib,subprocess,tempfile,time,resource,fcntl
Q=pathlib.Path(sys.argv[1]);LOCK=sys.argv[2]
CAP=64*1024*1024
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture(exe,key,b):
 now=time.monotonic();rc=None;fault=None
 with tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
  try:rc=subprocess.run([str(exe),'DOT0378/'+key,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=limits,timeout=12).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  o.seek(0);x=o.read();e.seek(0);y=e.read()
 if len(x)>CAP or len(y)>CAP:fault='stream-cap'
 elif rc is not None and rc<0:fault='signal-'+str(-rc)
 timing=None;diag=y.decode(errors='replace')
 if diag.startswith('TIMING '):
  try:timing=list(map(float,diag.split()[1:]))
  except ValueError:pass
 return dict(exit=rc,fault=fault,bytes=len(x),sha=hashlib.sha256(x).hexdigest(),err_sha=hashlib.sha256(y).hexdigest(),diagnostic=diag[:300],cpu=timing,wall=round(time.monotonic()-now,6))
base=pathlib.Path(sys.argv[3])
arms={'old':base,'index-sites':Q/'index-sites/build/evaluator','index-defs':Q/'index-defs/build/evaluator','index-distinct':Q/'index-distinct/build/evaluator','index-combined':Q/'index-combined/build/evaluator','scope':Q/'scope/build/evaluator','last':Q/'last/build/evaluator'}
timed={k:Q/f'timing-{k}/build/evaluator'for k in ('old','index-combined','scope','last')}
rows=list(map(json.loads,(Q/'draw/families.jsonl').open()))
with open(LOCK,'ab')as l:
 for r in rows:
  for stage in ('entry-stop','full'):
   d=json.loads(r['wire']);key=r['id']+'-'+stage;d['start']=key
   if stage=='entry-stop':d['context']['schedule']={'selection':['d','entry',1],'after':'commit','cause':'measure'}
   b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
   reps=2 if r['n']<=800 else 1
   # Whole records old and combined, then timing image(s); standalone arms at 400/1600/4000.
   for rep in range(reps):
    results={}
    for arm in ('old','index-combined')+ (('index-sites','index-defs','index-distinct') if r['n'] in (400,1600,4000) and rep==0 else ()):
     fcntl.flock(l,fcntl.LOCK_EX)
     try:regular=capture(arms[arm],key,b)
     finally:fcntl.flock(l,fcntl.LOCK_UN)
     x={'regular':regular}
     if arm in timed and regular['fault'] is None and regular['exit']==0:
      fcntl.flock(l,fcntl.LOCK_EX)
      try:m=capture(timed[arm],key,b)
      finally:fcntl.flock(l,fcntl.LOCK_UN)
      x['timed']=m;x['timed_same_stdout']=m['sha']==regular['sha'] and m['bytes']==regular['bytes'] and m['exit']==0 and m['fault'] is None
     results[arm]=x
    old=results['old']['regular']
    for arm,x in results.items():
     rr=x['regular'];x['equal_old']=rr['sha']==old['sha'] and rr['err_sha']==old['err_sha'] and rr['exit']==old['exit'] and rr['bytes']==old['bytes'] and rr['fault'] is None and old['fault'] is None
    print(json.dumps(dict(id=r['id'],family=r['family'],n=r['n'],stage=stage,rep=rep,profile='a3b-pair',input_bytes=len(b),results=results)),flush=True)
   # Peer baselines use different profile and L: never compare their output bytes to E3.
   if r['n'] in (100,400,1600,4000):
    d['context']['descriptors']['profile']='a4-live';d['grant']['L']=10000000
    d['start']=key+'-live';b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
    results={}
    for arm in ('scope','last'):
     fcntl.flock(l,fcntl.LOCK_EX)
     try:regular=capture(arms[arm],d['start'],b)
     finally:fcntl.flock(l,fcntl.LOCK_UN)
     x={'regular':regular}
     if regular['fault'] is None and regular['exit']==0:
      fcntl.flock(l,fcntl.LOCK_EX)
      try:m=capture(timed[arm],d['start'],b)
      finally:fcntl.flock(l,fcntl.LOCK_UN)
      x['timed']=m;x['timed_same_stdout']=m['sha']==regular['sha'] and m['bytes']==regular['bytes'] and m['exit']==0 and m['fault'] is None
     results[arm]=x
    print(json.dumps(dict(id=r['id'],family=r['family'],n=r['n'],stage=stage,rep=0,profile='a4-live',input_bytes=len(b),results=results)),flush=True)
