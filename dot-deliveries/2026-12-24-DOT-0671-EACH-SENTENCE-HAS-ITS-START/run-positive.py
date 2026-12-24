"""One fully funded ordinary purchase per pre-frozen small mathematical example.
Return public answer and aggregate charge/time/digest; never retain raw records.
"""
import hashlib,json,sys,subprocess,resource,time,threading
from pathlib import Path
T=Path(sys.argv[1]);EXE=Path(sys.argv[2]);OUT=Path(sys.argv[3])
assert hashlib.sha256(EXE.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(r):
 b=(T/(r['name']+'.json')).read_bytes();assert hashlib.sha256(b).hexdigest()==r['start_sha256']
 p=subprocess.Popen([str(EXE),'math671/'+r['name'],'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 t=time.monotonic();flags=[];paid=[0,0];result=None;h=hashlib.sha256();size=rows=0
 def kill(c):
  if p.poll() is None:flags.append(c);p.kill()
 timer=threading.Timer(15,kill,args=('time15s',));timer.start()
 p.stdin.write(b);p.stdin.close()
 for line in p.stdout:
  size+=len(line);rows+=1;h.update(line)
  if size>8*1024*1024:kill('stream8MiB');break
  v=json.loads(line)
  if v['kind']=='private-event':paid=[a+b for a,b in zip(paid,v['event_debit'])]
  elif v['kind']=='public-projection':result=v['projection'].get('result')
 err=p.stderr.read(1024*1024);code=p.wait();timer.cancel()
 return {'name':r['name'],'result':result,'paid':paid,'exit':code,'caps':flags,'rows':rows,'bytes':size,'record_sha256':h.hexdigest(),'start_sha256':r['start_sha256'],'seconds':round(time.monotonic()-t,3),'stderr_bytes':len(err),'matches':code==0 and not flags and result==r['expected'] and paid==r['paid']}
with OUT.open('w') as f:
 for r in json.loads((T/'FORECAST.json').read_text()):
  x=run(r);s=json.dumps(x,ensure_ascii=False,separators=(',',':'));f.write(s+'\n');f.flush();print(s,flush=True)
