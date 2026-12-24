import sys,pathlib,resource,subprocess,threading,hashlib,json,time,fcntl
from generate import build,Q
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def run(j,answer):
 raw=json.dumps(j,separators=(',',':')).encode();argv=[str(Q/'build/evaluator'),j['batch']+'/'+j['start'],'ordinary','program-stdin',str(len(raw))]
 t=time.monotonic();h=hashlib.sha256();n=lines=0;paid=None;projection=None;events=0;too_long=False
 p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd='/',env={})
 # input small; write before record stream begins
 p.stdin.write(raw);p.stdin.close()
 timer=threading.Timer(60,p.kill);timer.start();err={}
 def drain():
  b=p.stderr.read(100000);err.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 thread=threading.Thread(target=drain,daemon=True);thread.start()
 try:
  while b:=p.stdout.readline(16*1024*1024+1):
   h.update(b);n+=len(b);lines+=1
   if len(b)>16*1024*1024:too_long=True;p.kill();break
   r=json.loads(b)
   if r['kind']=='private-event':paid=r['committed_pair'];events+=1
   if r['kind']=='public-projection':projection=r['projection'].get('result')
  code=p.wait();thread.join(2)
 finally:timer.cancel()
 # Result can be integer or structured natural, verify exact via known envelope.
 return dict(exit=code,stderr=err,events=events,lines=lines,bytes=n,sha256=h.hexdigest(),start_sha256=hashlib.sha256(raw).hexdigest(),paid=paid,result=projection if type(projection) in (int,type(None)) else None,result_type=type(projection).__name__,expected=answer,correct=projection==answer,seconds=time.monotonic()-t,limit=too_long)
if __name__=='__main__':
 with open(Q.parent/'loom-workshop-r5/build.lock','a') as lock:
  for n in map(int,sys.argv[2:]):
   for rule in range(1,11):
    for after in (False,True):
     j,expect=build(n,rule,after)
     fcntl.flock(lock,fcntl.LOCK_EX)
     try:x=run(j,expect)
     finally:fcntl.flock(lock,fcntl.LOCK_UN)
     print(json.dumps(dict(size=n,rule=rule,after=after,**x)),flush=True)
