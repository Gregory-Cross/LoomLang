"""Actual reference-v-reference stream exercise, not native or attested compare."""
from harness import S,fixture,q,resource,sys,pathlib,json,hashlib,subprocess,threading,time,fcntl
class Blocks:
 def __init__(self,p):self.p=p;self.h=hashlib.sha256();self.n=0;self.k=0;self.items=[]
 def read(self,n):
  x=self.p.read(n);i=0
  while i<len(x):
   j=x.find(b'\n',i);end=len(x) if j<0 else j+1;self.h.update(x[i:end]);self.n+=end-i
   if j>=0:
    self.k+=1
    if self.k==10000:
     self.items.append(dict(lines=self.k,bytes=self.n,sha256=self.h.hexdigest()));self.h=hashlib.sha256();self.k=self.n=0
   i=end
  if not x and self.n:self.items.append(dict(lines=self.k,bytes=self.n,sha256=self.h.hexdigest()));self.n=self.k=0
  return x
def make(n):
 j=json.loads(json.dumps(fixture['start']));j['grant']={'W':200000000,'C':200000000};j['pool']['v0']=n;j['pool']['zero']=0;j['pool']['one']=1
 j['program']={'entry':'d','definitions':{
 'd':{'parameters':['p'],'root':'go','sites':{'go':['call','f',['arg']],'arg':['local','d.p']}},
 'f':{'parameters':['p'],'root':'branch','sites':{
 'branch':['case_of','cmp','order',[[1,'done']], 'next'],
 'cmp':['prim','compare',['x','z']],'x':['local','f.p'],'z':['literal','zero'],
 'done':['local','f.p'],'next':['call','f',['dec']],
 'dec':['prim','sub',['x2','o']],'x2':['local','f.p'],'o':['literal','one']}}}}
 j['selection']=['d','go',1];j['start']='long-countdown';return json.dumps(j,separators=(',',':')).encode()
def run(n,obs):
 raw=make(n);start=json.loads(raw,parse_int=str);key=start['batch']+'/'+start['start'];argv=[str(q/'build/evaluator'),key,obs,'program-stdin',str(len(raw))]
 t=time.monotonic();s=S.Session(120,2**31,2**24);r={'first':None};ch=[];feeds=[];diags=[];dr=[];blocks=[]
 for i in range(2):
  c=subprocess.Popen(argv,cwd='/',env={},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0);ch.append(c)
  feed=S.Feeder(c.stdin,raw);feed.start();feeds.append(feed)
  block=Blocks(c.stdout);blocks.append(block);d=s.reader(block,i);d.start();dr.append(d)
  info={}
  def diag(c=c,info=info):
   h=hashlib.sha256();n=0
   while x:=c.stderr.read(65536):h.update(x);n+=len(x)
   info.update(bytes=n,sha256=h.hexdigest())
  worker=threading.Thread(target=diag,daemon=True);worker.start();diags.append((worker,info))
 def ended(i):
  while ch[i].poll() is None or dr[i].is_alive():s.check();time.sleep(.002)
  return ch[i].returncode==0 and dr[i].eof and diags[i][1].get('bytes')==0
 end=S.Ending(start,obs);error=None
 try:together=S.compare_rows(s,r,end,ended)
 except Exception as e:together=False;error=str(e)
 s.cancel.set()
 for c in ch:
  if c.poll() is None:c.kill()
 for c in ch:c.wait(timeout=15)
 for worker in dr+feeds+[x[0] for x in diags]:worker.join(10)
 return dict(n=n,observer=obs,start_sha256=hashlib.sha256(raw).hexdigest(),reference_executable_sha256=hashlib.sha256((q/'build/evaluator').read_bytes()).hexdigest(),second_process_same_executable_sha256=hashlib.sha256((q/'build/evaluator').read_bytes()).hexdigest(),pair='same reference executable, independent processes',together=together,result=end.result,complete=end.complete,error=error,exits=[c.returncode for c in ch],stderr=[x[1] for x in diags],streams=[d.binding for d in dr],chunks=[x.items for x in blocks],wall=time.monotonic()-t,rss_self=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,rss_children=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
if __name__=='__main__':
 with open(q.parent/'loom-workshop-r5/build.lock','a') as lock:
  for n in map(int,sys.argv[2:]):
   for obs in ('ordinary','linked-exact'):
    fcntl.flock(lock,fcntl.LOCK_EX)
    try:print(json.dumps(run(n,obs)),flush=True)
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
