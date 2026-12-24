import pathlib,subprocess,json,hashlib,sys,resource,fcntl,collections,time
r=pathlib.Path(sys.argv[1]);ref=pathlib.Path(sys.argv[2]);h=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
results=[];i=0
with open(r.parent/'loom-workshop-r5/build.lock','w') as lock:
 try:
  for x in json.loads((r/'delivery/THIRTY.json').read_text()):
   p=r/'delivery/thirty-starts'/(x['name']+'.json');b=p.read_bytes();assert h(b)==x['sha256']
   try:d=json.loads(b);k=d.get('batch','x')+'/'+d.get('start',x['name'])
   except Exception:k='x/'+x['name']
   for o in ('ordinary','linked-exact'):
    if i%10==0:fcntl.flock(lock,fcntl.LOCK_EX)
    a=subprocess.run(['node',str(r/'delivery/model/blind.mjs'),str(p),o],capture_output=True,timeout=12,preexec_fn=cap)
    c=subprocess.run([str(ref),k,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
    lines=list(map(json.loads,a.stdout.splitlines()));q=lines[-1] if lines else {};pr=q.get('projection',{});end='return' if 'result'in pr else 'stop' if 'stop'in pr else 'failure' if 'failure'in pr else 'pre-entry' if 'report'in q else 'document-error' if a.returncode==2 else 'incomplete'
    results.append(dict(name=x['name'],observer=o,model_exit=a.returncode,reference_exit=c.returncode,model_sha=h(a.stdout),ref_sha=h(c.stdout),agree=(a.returncode,a.stdout)==(c.returncode,c.stdout),ending=end,detail=pr.get('stop',q.get('report',{}).get('cause','')),events=len([x for x in lines if x.get('kind')=='private-event'])))
    i+=1
    if i%10==0:fcntl.flock(lock,fcntl.LOCK_UN)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
print(json.dumps(results,indent=2))
