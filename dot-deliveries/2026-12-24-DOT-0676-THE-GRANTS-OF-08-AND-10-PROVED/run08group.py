"""One bounded shared-lock lease per group of five already frozen healthy starts.
Each child retains original shelf cap, no records stored. Resume completed rows."""
from pathlib import Path
import json,sys,runpy,hashlib,subprocess,tempfile,os,time,fcntl,resource,signal
def run_all(graph_path,adapter_path,panel_path,exe,lock,dest):
 graph=json.loads(Path(graph_path).read_text());adapter=runpy.run_path(str(Path(adapter_path)));rows=json.loads(Path(panel_path).read_text())
 exe=str(Path(exe).resolve());exe_hash=hashlib.sha256(Path(exe).read_bytes()).hexdigest()
 past=[json.loads(l) for l in Path(dest).read_text().splitlines()] if Path(dest).exists() else []
 done={r['n'] for r in past if r['status']=='complete'}
 rows=[r for r in rows if r['n'] not in done]
 def save(d):
  with open(dest,'a') as f:f.write(json.dumps(d,separators=(',',':'))+'\n')
  print(json.dumps(d,separators=(',',':')),flush=True)
 def limits():
  resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
  resource.setrlimit(resource.RLIMIT_FSIZE,(adapter['MAX_STDERR'],adapter['MAX_STDERR']))
 def one(r):
  doc,b,claim=adapter['make_start'](graph,'prime',r['input'],profile='a4-pair')
  assert hashlib.sha256(b).hexdigest()==r['start_sha256'] and len(b)==r['start_bytes']
  g=r['simple'];assert [doc['grant']['W'],doc['grant']['C']]==g
  d={'n':r['n'],'start_sha256':r['start_sha256'],'grant':g,'evaluator_sha256':exe_hash,'expected':claim}
  t=time.monotonic();h=hashlib.sha256();total=0;count=0;paid=None;result=None;cap=False
  with tempfile.TemporaryFile() as err:
   p=subprocess.Popen(['timeout','60',exe,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,preexec_fn=limits)
   p.stdin.write(b);p.stdin.close()
   limit=adapter['MAX_STDOUT']
   while True:
    line=p.stdout.readline(limit-total+1)
    if not line:break
    h.update(line);total+=len(line)
    if total>limit:
     cap=True;p.stdout.close();p.terminate();break
    if not line.endswith(b'\n'):break
    count+=1;z=json.loads(line)
    v=z.get('committed_pair')
    if isinstance(v,list) and len(v)==2:paid=v
    if z.get('kind')=='public-projection':result=z['projection'].get('result')
   p.wait();err.seek(0);stderr=err.read(adapter['MAX_STDERR'])
  status='stream cap, incomplete' if cap else 'complete' if p.returncode==0 and result is not None else 'incomplete'
  observed=result if isinstance(result,str) else None
  d.update(status=status,exit=p.returncode,elapsed=round(time.monotonic()-t,5),record_bytes=total,complete_lines=count,record_sha256=h.hexdigest(),stderr_bytes=len(stderr),ending=observed,paid=paid if status=='complete' else None,expected_match=observed==claim if status=='complete' else False)
  return d
 for at in range(0,len(rows),5):
  group=rows[at:at+5]
  with open(lock,'rb') as L:
   def alarm(*args):raise TimeoutError('lock wait cap')
   previous=signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
   try:fcntl.flock(L,fcntl.LOCK_EX)
   except TimeoutError:
    for r in rows[at:]:save({'n':r['n'],'grant':r['simple'],'start_sha256':r['start_sha256'],'status':'NOT RUN lock wait reached'})
    return
   finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
   started=time.monotonic()
   for r in group:
    if time.monotonic()-started>20:
     # End this natural group lease early and resume no extra work in it.
     save({'n':r['n'],'grant':r['simple'],'start_sha256':r['start_sha256'],'status':'NOT RUN group lease budget reached'})
     continue
    save(one(r))
   fcntl.flock(L,fcntl.LOCK_UN)
if __name__=='__main__':run_all(*sys.argv[1:])
