"""One persistent model process, fresh evaluator per purchase. Frozen starts; compare digests."""
import argparse,fcntl,hashlib,json,pathlib,resource,shlex,subprocess,sys,select
import generate
ap=argparse.ArgumentParser();ap.add_argument('--model',required=True);ap.add_argument('--ref',required=True);ap.add_argument('--out',required=True);ap.add_argument('--start',type=int,default=0);ap.add_argument('--limit',type=int,default=10000);ap.add_argument('--controls',action='store_true');a=ap.parse_args()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def summ(p):return {'exit':p.returncode,'size':len(p.stdout),'sha256':hashlib.sha256(p.stdout).hexdigest()}
def cli(d,b,o):
 try:
  p=subprocess.run(['node',a.model,'/dev/stdin',o],input=b,capture_output=True,timeout=12,preexec_fn=cap)
  return summ(p)
 except subprocess.TimeoutExpired:return {'exit':'timeout'}
m=subprocess.Popen(['node','delivery/batch-model.mjs',a.model],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,preexec_fn=cap)
from collections import Counter
cnt=Counter()
try:
 with open(a.out,'w') as out,open('../loom-workshop-r5/build.lock','w') as lock:
  for i,d in enumerate(generate.starts()):
   if not a.start<=i<a.limit:continue
   b=(json.dumps(d,separators=(',',':'))+'\n').encode();o=('ordinary','linked-exact')[i%2]
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:
    m.stdin.write(json.dumps({'start':b.decode(),'observer':o})+'\n');m.stdin.flush()
    if not select.select([m.stdout],[],[],12)[0]:raise TimeoutError('model timeout')
    line=m.stdout.readline()
    if not line:raise RuntimeError('model ended')
    model=json.loads(line)
    if a.controls: ref=cli(d,b,o)
    else:
     try:ref=summ(subprocess.run([a.ref,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap))
     except subprocess.TimeoutExpired:ref={'exit':'timeout'}
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
   v='match' if model==ref and model['exit'] in (0,2) else 'different' if model['exit'] in (0,2) and ref['exit'] in (0,2) else 'incomplete'
   cnt[v]+=1;out.write(json.dumps({'index':i,'observer':o,'start_sha256':hashlib.sha256(b).hexdigest(),'model':model,'target':ref,'verdict':v},separators=(',',':'))+'\n');out.flush()
finally:
 m.stdin.close();m.terminate();m.wait(timeout=10)
print(dict(cnt))
