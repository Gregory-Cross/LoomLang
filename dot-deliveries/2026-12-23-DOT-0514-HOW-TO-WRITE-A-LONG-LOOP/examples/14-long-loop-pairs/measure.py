"""Bounded aggregate measurement of a complete illustrative E3 start."""
import sys,pathlib,json,subprocess,hashlib,threading,resource
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
exe=pathlib.Path(sys.argv[1]).resolve();raw=pathlib.Path(sys.argv[2]).read_bytes().removesuffix(b'\n');x=json.loads(raw)
p=subprocess.Popen([str(exe),x['batch']+'/'+x['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
p.stdin.write(raw);p.stdin.close();h=hashlib.sha256();total=lines=events=0;paid=None;result=None;err=[]
def drain():err.append(p.stderr.read(100001))
t=threading.Thread(target=drain,daemon=True);t.start();timer=threading.Timer(60,p.kill);timer.start()
try:
 while b:=p.stdout.readline(16*1024*1024+1):
  if len(b)>16*1024*1024:p.kill();raise ValueError('line limit')
  h.update(b);total+=len(b);lines+=1;r=json.loads(b)
  if r['kind']=='private-event':events+=1;paid=r['committed_pair']
  if r['kind']=='public-projection':result=r['projection'].get('result')
 code=p.wait();t.join(2)
finally:timer.cancel()
print(json.dumps(dict(exit=code,bytes=total,lines=lines,events=events,paid=paid,result=result,sha256=h.hexdigest(),start_sha256=hashlib.sha256(raw).hexdigest(),stderr_bytes=len(err[0]) if err else None)))
sys.exit(0 if code==0 and err and not err[0] and type(result)==int else 1)
