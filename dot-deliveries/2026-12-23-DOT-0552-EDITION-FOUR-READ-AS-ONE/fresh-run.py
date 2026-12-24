"""Actual author Linux evaluator vs independent page model. One lock per pair."""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,sys,select,importlib.util,collections,time
p=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('g',p/'fresh-generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
ap=argparse.ArgumentParser();ap.add_argument('--ref',required=True);ap.add_argument('--lock',required=True);ap.add_argument('--out',required=True);ap.add_argument('--start',type=int,default=0);ap.add_argument('--limit',type=int,default=20000);a=ap.parse_args()
def cap(): resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def summ(t):return (t.returncode,len(t.stdout),hashlib.sha256(t.stdout).hexdigest())
m=subprocess.Popen(['node',str(p/'batch-model.mjs'),str(p/'model/blind.mjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1,preexec_fn=cap)
cnt=collections.Counter();start=time.monotonic()
try:
 with open(a.out,'w') as out,open(a.lock,'w') as lock:
  for i,op,arm,o,d in g.starts():
   if not a.start<=i<a.limit:continue
   b=(json.dumps(d,separators=(',',':'))+'\n').encode()
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:
    m.stdin.write(json.dumps({'start':b.decode(),'observer':o})+'\n');m.stdin.flush()
    if not select.select([m.stdout],[],[],12)[0]:raise TimeoutError('model timeout')
    line=m.stdout.readline()
    if not line:raise RuntimeError('model ended')
    md=json.loads(line);model=(md['exit'],md['size'],md['sha256'])
    try:
     ref=summ(subprocess.run([a.ref,d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap))
    except subprocess.TimeoutExpired:ref=('timeout',None,None)
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
   v='match' if model==ref and model[0] in (0,2) else 'different' if model[0] in (0,2) and ref[0] in (0,2) else 'incomplete'
   cnt[(op,arm,v)]+=1
   out.write(json.dumps({'index':i,'op':op,'arm':arm,'observer':o,'start_sha256':hashlib.sha256(b).hexdigest(),'model':model,'target':ref,'verdict':v},separators=(',',':'))+'\n');out.flush()
   if (i+1)%500==0: print('completed',i+1,dict(cnt),flush=True)
finally:
 m.stdin.close();m.terminate();m.wait(timeout=10)
print('complete',sum(cnt.values()),dict(cnt),'seconds',round(time.monotonic()-start,2))
