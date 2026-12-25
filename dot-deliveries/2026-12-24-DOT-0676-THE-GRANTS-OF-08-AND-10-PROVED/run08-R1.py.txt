"""Bounded ordinary healthy shelf run. No raw records retained or printed."""
from pathlib import Path
import json,sys,runpy,hashlib,subprocess,tempfile,os,time,fcntl,resource,signal
def run_all(graph_path,adapter_path,panel_path,exe,lock,dest):
 graph=json.loads(Path(graph_path).read_text());adapter=runpy.run_path(str(Path(adapter_path)));rows=json.loads(Path(panel_path).read_text())
 exe=str(Path(exe).resolve());exe_hash=hashlib.sha256(Path(exe).read_bytes()).hexdigest()
 for r in rows:
  doc,b,claim=adapter['make_start'](graph,'prime',r['input'],profile='a4-pair')
  assert hashlib.sha256(b).hexdigest()==r['start_sha256'] and len(b)==r['start_bytes']
  g=r['simple']; assert list(doc['grant'].values())==g or [doc['grant']['W'],doc['grant']['C']]==g
  d={'n':r['n'],'start_sha256':r['start_sha256'],'grant':g,'evaluator_sha256':exe_hash,'expected':claim}
  with open(lock,'rb') as L:
   def alarm(*args):raise TimeoutError("lock wait cap")
   previous=signal.signal(signal.SIGALRM,alarm)
   signal.alarm(180)
   try:fcntl.flock(L,fcntl.LOCK_EX)
   except TimeoutError:d.update(status='NOT RUN lock wait reached')
   finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
   if 'status' not in d:
    t=time.monotonic();h=hashlib.sha256();total=0;count=0;paid=None;result=None;cap=False
    def limits():
     resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
     resource.setrlimit(resource.RLIMIT_FSIZE,(adapter['MAX_STDERR'],adapter['MAX_STDERR']))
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
      count+=1
      z=json.loads(line)
      earlier=z.get('committed_pair')
      if isinstance(earlier,list) and len(earlier)==2:paid=earlier
      if z.get('kind')=='public-projection':result=z['projection'].get('result')
     p.wait();err.seek(0);stderr=err.read(adapter['MAX_STDERR'])
    status='stream cap, incomplete' if cap else 'complete' if p.returncode==0 and result is not None else 'incomplete'
    # Public answer alone and aggregate committed pair; not internal event content.
    observed=result if isinstance(result,str) else None
    d.update(status=status,exit=p.returncode,elapsed=round(time.monotonic()-t,5),record_bytes=total,complete_lines=count,record_sha256=h.hexdigest(),stderr_bytes=len(stderr),ending=observed,paid=paid if status=='complete' else None,expected_match=observed==claim if status=='complete' else False)
   fcntl.flock(L,fcntl.LOCK_UN)
  with open(dest,'a') as f:f.write(json.dumps(d,separators=(',',':'))+'\n')
  print(json.dumps(d,separators=(',',':')),flush=True)
  if d["status"]=="NOT RUN lock wait reached":break
if __name__=='__main__':run_all(*sys.argv[1:])
