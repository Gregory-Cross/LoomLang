import sys,hashlib,json,resource,fcntl,subprocess,signal,time,tempfile
from pathlib import Path
def run(d,ev,lock):
 b=Path(d).read_bytes();x=json.loads(b);h=hashlib.sha256();size=lines=0;last=None;reason=None
 def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 with open(lock,'r') as lk,tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(b);inp.seek(0)
  def stop(*_):raise TimeoutError("lock wait cap")
  signal.signal(signal.SIGALRM,stop);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--kill-after=2s','60',ev,x['batch']+'/'+x['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   z=p.stdout.readline((8<<20)+1)
   if not z:break
   lines+=1;size+=len(z);h.update(z)
   if size>2<<30 or len(z)>8<<20:reason='stream cap';p.stdout.close();break
   last=json.loads(z,parse_int=lambda s:int(s) if len(s)<=100 else s)
  rc=p.wait();fcntl.flock(lk,fcntl.LOCK_UN)
  end=last.get('projection') if last and last.get('kind')=='public-projection' else None
  if rc:reason=reason or ('time cap' if rc in (124,137) else 'nonzero exit')
  if not end or end.get('stop') is not None:reason=reason or 'no complete answer'
  return dict(complete=reason is None,result=end.get('result') if end else None,reason=reason,exit=rc,lines=lines,bytes=size,sha256=h.hexdigest(),seconds=round(time.monotonic()-t,6),start_sha256=hashlib.sha256(b).hexdigest())
if __name__=='__main__':print(json.dumps(run(*sys.argv[1:])))
