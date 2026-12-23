import importlib.util,sys,pathlib,signal,tempfile,fcntl,subprocess,os,time,json,hashlib,resource
from run import Q,D,IMG,encode,template,make,original,sizes,Meter,End,timer
A=next((Q/'inputs/dot-deliveries').glob('*0447*'));spec=importlib.util.spec_from_file_location('prior_delta',A/'delta.py');delta=importlib.util.module_from_spec(spec);spec.loader.exec_module(delta)
def run(i,n,x):
 doc,raw,claim=encode(template(i),i,x);streams={k:Meter() for k in ['raw','D1']};enc=delta.D1();dec=delta.D1();at=0;peak=0;final=None;err=None
 with (Q.parent/'loom-workshop-r5/build.lock').open('ab') as lock,tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as stderr:
  inp.write(raw);inp.seek(0);fcntl.flock(lock,fcntl.LOCK_EX);tick=time.monotonic()
  p=subprocess.Popen([str(IMG),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=stderr)
  signal.signal(signal.SIGALRM,timer);signal.setitimer(signal.ITIMER_REAL,90 if n==1009 else 30)
  try:
   for b in p.stdout:
    x=delta.load(b);l=delta.dump(enc.line(x));assert delta.dump(dec.read(delta.load(l)))==b
    streams['raw'].add(b);streams['D1'].add(l);at+=1;peak=max(peak,len(b))
    if x.get('kind')=='public-projection':final=x
   _,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  except Exception as e:
   err='TIMEOUT' if isinstance(e,End) else f'{type(e).__name__}: {e}'
   p.kill();_,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  finally:signal.setitimer(signal.ITIMER_REAL,0);p.stdout.close()
  elapsed=time.monotonic()-tick;stderr.seek(0);eb=stderr.read(500).decode(errors='replace')
 return dict(family=i+8,size=n,status='COMPLETE' if p.returncode==0 and final and err is None else err or 'NO_TERMINAL',lines=at,peak_line=peak,seconds=elapsed,child_rss_kib=u.ru_maxrss,consumer_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,terminal=final,stderr=eb,exit=p.returncode,input_sha256=hashlib.sha256(raw).hexdigest(),streams={k:v.finish() for k,v in streams.items()})
if __name__=='__main__':
 panel=[(i,sizes[i][j],make(i,sizes[i][j])) for j in range(4) for i in range(6)]
 panel += [(i,'original-'+str(j),original(i,j)) for j in (1,2) for i in range(6)]
 spent=0
 with (D/'DIRECT-REMAINING.jsonl').open('w',buffering=1) as f:
  for i,n,x in panel:
   if spent>=120:break
   r=run(i,n,x);spent+=r['seconds'];f.write(json.dumps(r,ensure_ascii=False)+'\n');print(i+8,n,r['status'],r['lines'],flush=True)
